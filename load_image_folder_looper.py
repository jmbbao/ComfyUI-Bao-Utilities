# 
# Created with the help of Gemini IA
# Load Image Folder Looper 📁 v0.1
# 

import os
import hashlib
import torch
import numpy as np
from PIL import Image, ImageOps, ImageSequence
import folder_paths


class LoadImageFolderLooper:
    # Estado ligero en memoria por directorio/filtro
    # Solo guardamos el índice actual y la firma del directorio
    _STATE = {}

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "directory": ("STRING", {
                    "default": "",
                    "tooltip": "Folder path (relative to input or absolute)"
                }),
                "name_filter": ("STRING", {
                    "default": "",
                    "tooltip": "Optional: loads only images with this text in the name"
                }),
                "start_index": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 1000000,
                    "tooltip": "Index to start from when initiating a run (resets to this if not auto-looping)"
                }),
                "image_load_limit": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 10000,
                    "tooltip": "Limit on number of images to load (0 = no limit)"
                }),
                "launch_workflows": ("BOOLEAN", {
                    "default": True,
                    "tooltip": "Automatically queue next run while images remain"
                }),
            }
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING", "INT", "INT", "BOOLEAN")
    RETURN_NAMES = ("IMAGE", "MASK", "filename", "index", "total", "has_more")
    OUTPUT_IS_LIST = (False, False, False, False, False, False)
    OUTPUT_NODE = True
    FUNCTION = "load_next_image"
    CATEGORY = "image"

    @classmethod
    def _resolve_dir(cls, directory):
        if not os.path.isabs(directory):
            return os.path.join(folder_paths.get_input_directory(), directory)
        return directory

    @classmethod
    def _list_files(cls, dir_path, name_filter="", image_load_limit=0):
        valid_extensions = (".png", ".jpg", ".jpeg", ".webp")
        files = sorted([
            f for f in os.listdir(dir_path)
            if f.lower().endswith(valid_extensions) and os.path.isfile(os.path.join(dir_path, f))
        ])
        if name_filter:
            files = [f for f in files if name_filter in f]
        if image_load_limit > 0:
            files = files[:image_load_limit]
        return files

    @classmethod
    def _dir_signature(cls, dir_path, files):
        m = hashlib.md5()
        for f in files:
            fp = os.path.join(dir_path, f)
            m.update(f.encode("utf-8"))
            m.update(str(os.path.getmtime(fp)).encode("utf-8"))
        return m.hexdigest()

    def load_next_image(
        self,
        directory,
        name_filter="",
        start_index=0,
        image_load_limit=0,
        launch_workflows=False,
    ):
        dir_path = self._resolve_dir(directory)
        if not os.path.exists(dir_path):
            raise FileNotFoundError(f"The specified directory does not exist: {dir_path}")

        files = self._list_files(dir_path, name_filter=name_filter, image_load_limit=image_load_limit)
        if not files:
            raise ValueError(f"No valid images were found in the directory: {dir_path}")

        total = len(files)
        sig = self._dir_signature(dir_path, files)
        safe_start = max(0, int(start_index))
        
        # Clave identificativa única por carpeta/filtro/límite
        state_key = f"{os.path.abspath(dir_path)}|{name_filter}|{image_load_limit}"

        # Si launch_workflows está en OFF, o si es la primera vez,
        # o si la firma de archivos ha cambiado, RESETEAMOS al start_index solicitado
        if not launch_workflows or state_key not in self._STATE or self._STATE[state_key].get("sig") != sig:
            self._STATE[state_key] = {"index": safe_start, "sig": sig}
        
        state = self._STATE[state_key]
        idx = state["index"]

        # Si por algún motivo el start_index externo cambió (el usuario lo editó en la UI), respetarlo:
        if idx < safe_start:
            idx = safe_start
            state["index"] = idx

        # Caso sin más imágenes
        if idx >= total:
            # Reseteamos el estado para que la próxima ejecución empiece limpia desde safe_start
            state["index"] = safe_start
            empty_img = torch.zeros((1, 64, 64, 3), dtype=torch.float32, device="cpu")
            empty_mask = torch.zeros((1, 64, 64), dtype=torch.float32, device="cpu")
            result = (empty_img, empty_mask, "", idx, total, False)
            return {
                "ui": {
                    "has_more": [False],
                    "index": [idx],
                    "total": [total],
                    "launch_workflows": [False],
                },
                "result": result,
            }

        filename = files[idx]
        image_path = os.path.join(dir_path, filename)
        base_filename = os.path.splitext(filename)[0]

        with Image.open(image_path) as img:
            frame = None
            for i in ImageSequence.Iterator(img):
                frame = ImageOps.exif_transpose(i)
                if frame.mode == "I":
                    frame = frame.point(lambda p: p * (1 / 255))
                break

            if frame is None:
                raise ValueError(f"Could not read frame from image: {image_path}")

            image_rgb = frame.convert("RGB")
            w, h = image_rgb.size

            image_np = np.array(image_rgb).astype(np.float32) / 255.0
            image_tensor = torch.from_numpy(image_np)[None, ...]

            if "A" in frame.getbands():
                mask_np = np.array(frame.getchannel("A")).astype(np.float32) / 255.0
                mask_tensor = (1.0 - torch.from_numpy(mask_np))[None, ...]
            else:
                mask_tensor = torch.zeros((1, h, w), dtype=torch.float32, device="cpu")

        # Avanzamos el puntero para la próxima ejecución
        state["index"] = idx + 1
        has_more = (idx + 1) < total
        
        # Si no hay más, o si launch_workflows está apagado, reseteamos para la próxima vez
        if not has_more:
            state["index"] = safe_start

        result = (image_tensor, mask_tensor, base_filename, idx, total, has_more)

        return {
            "ui": {
                "has_more": [has_more],
                "index": [idx],
                "total": [total],
                "launch_workflows": [launch_workflows],
            },
            "result": result,
        }

    @classmethod
    def IS_CHANGED(
        cls,
        directory,
        name_filter="",
        start_index=0,
        image_load_limit=0,
        launch_workflows=False,
    ):
        # Fuerza reevaluación en cada ejecución
        return f"{os.times().elapsed}_{start_index}_{launch_workflows}"

    @classmethod
    def VALIDATE_INPUTS(
        cls,
        directory,
        name_filter="",
        start_index=0,
        image_load_limit=0,
        launch_workflows=False,
    ):
        if not directory:
            return "You must specify a directory."
        if start_index < 0:
            return "start_index must be 0 or greater."
        return True
