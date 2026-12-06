import os
import tempfile
import sys
from types import ModuleType
import torch
import soundfile as sf
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

# --- Estrategias de Reducción de Ruido extraídas ---

class INoiseReductionStrategy(ABC):
    @abstractmethod
    def process(self, input_path: str, output_path: str) -> None:
        pass


class SpectralGatingStrategy(INoiseReductionStrategy):
    def process(self, input_path: str, output_path: str) -> None:
        import noisereduce as nr

        logger.info("Initializing Spectral Gating process...")
        audio_data, sample_rate = sf.read(input_path, dtype="float32")

        if len(audio_data.shape) > 1:
            audio_data = audio_data.T
            reduced_audio = nr.reduce_noise(
                y=audio_data, sr=sample_rate, prop_decrease=0.8
            )
            reduced_audio = reduced_audio.T
        else:
            reduced_audio = nr.reduce_noise(
                y=audio_data, sr=sample_rate, prop_decrease=0.8
            )

        sf.write(output_path, reduced_audio, sample_rate)


class DeepFilterNetStrategy(INoiseReductionStrategy):
    @torch.inference_mode()
    def process(self, input_path: str, output_path: str) -> None:
        logger.info("Loading Deep Learning libraries and validating dependencies...")
        
        # --- PARCHE DE COMPATIBILIDAD TORCHAUDIO ---
        if "torchaudio.backend" not in sys.modules:
            backend_mod = ModuleType("torchaudio.backend")
            common_mod = ModuleType("torchaudio.backend.common")
            class AudioMetaData:
                pass
            common_mod.AudioMetaData = AudioMetaData
            sys.modules["torchaudio.backend"] = backend_mod
            sys.modules["torchaudio.backend.common"] = common_mod
        # -------------------------------------------

        try:
            from df.enhance import enhance, init_df
        except OSError as e:
            if "WinError 127" in str(e):
                raise RuntimeError(
                    "Architectural conflict detected in PyTorch & Torchaudio DLLs (WinError 127). "
                    "Resolution: Execute 'pip uninstall torch torchaudio -y' followed by 'pip install torch torchaudio'."
                ) from e
            raise

        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Initializing DeepFilterNet (Device: {device.upper()})...")

        model, df_state, _ = init_df(config_allow_defaults=True)
        model = model.to(device).eval()

        # Cargar audio con soundfile
        audio_data, sr = sf.read(input_path, dtype="float32")
        
        target_sr = df_state.sr()
        if sr != target_sr:
            import librosa
            audio_data = librosa.resample(audio_data, orig_sr=sr, target_sr=target_sr, axis=0)
            sr = target_sr

        if len(audio_data.shape) == 1:
            audio = torch.from_numpy(audio_data).unsqueeze(0) # (1, samples)
        else:
            audio = torch.from_numpy(audio_data.T) # (channels, samples)

        # NOTA: Mantenemos el audio en CPU ya que df.analysis requiere .numpy()
        chunk_size = int(df_state.sr() * 10)
        audio_chunks = torch.split(audio, chunk_size, dim=1)
        enhanced_chunks = []

        for chunk in audio_chunks:
            enhanced_chunk = enhance(model, df_state, chunk)
            enhanced_chunks.append(enhanced_chunk)
            if device == "cuda":
                torch.cuda.empty_cache()

        enhanced = torch.cat(enhanced_chunks, dim=1)
        logger.info("DeepFilterNet inference completed. Saving audio...")
        
        enhanced_np = enhanced.cpu().numpy()
        if enhanced_np.shape[0] == 1:
            enhanced_np = enhanced_np.squeeze(0)
        else:
            enhanced_np = enhanced_np.T

        sf.write(output_path, enhanced_np, df_state.sr())


# --- Nodo para ComfyUI ---

class AudioNoiseReductionNode:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "audio": ("AUDIO",),
                "method": (["Spectral Gating", "DeepFilterNet 3"], {
                    "default": "DeepFilterNet 3"
                }),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("audio",)
    FUNCTION = "reduce_noise"
    CATEGORY = "audio/processing"

    def reduce_noise(self, audio, method):
        waveform = audio["waveform"]
        sample_rate = audio["sample_rate"]

        if method == "Spectral Gating":
            strategy = SpectralGatingStrategy()
        elif method == "DeepFilterNet 3":
            strategy = DeepFilterNetStrategy()
        else:
            raise ValueError(f"Unknown method: {method}")

        batch_size = waveform.shape[0]
        processed_waveforms = []

        for i in range(batch_size):
            single_waveform = waveform[i].cpu().numpy()
            if single_waveform.shape[0] == 1:
                single_waveform = single_waveform.squeeze(0)
            else:
                single_waveform = single_waveform.T

            fd_in, input_temp = tempfile.mkstemp(suffix=".wav")
            os.close(fd_in)
            fd_out, output_temp = tempfile.mkstemp(suffix=".wav")
            os.close(fd_out)

            try:
                sf.write(input_temp, single_waveform, sample_rate)
                
                strategy.process(input_temp, output_temp)
                
                processed_data, out_sr = sf.read(output_temp, dtype="float32")
                
                if len(processed_data.shape) == 1:
                    processed_tensor = torch.from_numpy(processed_data).unsqueeze(0)
                else:
                    processed_tensor = torch.from_numpy(processed_data.T)

                sample_rate = out_sr
                processed_waveforms.append(processed_tensor)

            finally:
                if os.path.exists(input_temp):
                    os.remove(input_temp)
                if os.path.exists(output_temp):
                    os.remove(output_temp)

        min_len = min(w.shape[-1] for w in processed_waveforms)
        trimmed_waveforms = [w[:, :min_len] for w in processed_waveforms]
        final_waveform = torch.stack(trimmed_waveforms, dim=0)

        return ({"waveform": final_waveform, "sample_rate": sample_rate},)
