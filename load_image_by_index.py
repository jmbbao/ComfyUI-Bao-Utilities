#
# Created with the help of Gemini IA
# Bao-Load Image By Index 📁
#

import os
import torch
import numpy as np
from PIL import Image, ImageOps, ImageSequence
import folder_paths


class BaoLoadImageByIndex:
    VALID_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "directory": ("STRING", {
                    "default": "",
                    "tooltip": "Folder path (relative to input or absolute)"
                }),
                "index": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 1000000,
                    "forceInput": True,
                    "tooltip": "Image index to load (e.g. connected from Bao-Load Image Folder Looper)"
                }),
            },
            "optional": {
                "name_filter": ("STRING", {
                    "default": "",
                    "tooltip": "Optional: filter files containing this text in the name"
                }),
            }
        }

    RETURN_TYPES = ("IMAGE", "MASK", "STRING")
    RETURN_NAMES = ("IMAGE", "MASK", "filename")
    FUNCTION = "load_image_by_index"
    CATEGORY = "image"

    @classmethod
    def _resolve_dir(cls, directory):
        if not os.path.isabs(directory):
            return os.path.join(folder_paths.get_input_directory(), directory)
        return directory

    @classmethod
    def _list_files(cls, dir_path, name_filter=""):
        files = sorted([
            f for f in os.listdir(dir_path)
            if f.lower().endswith(cls.VALID_EXTENSIONS) and os.path.isfile(os.path.join(dir_path, f))
        ])
        if name_filter:
            files = [f for f in files if name_filter in f]
        return files

    def load_image_by_index(self, directory, index, name_filter=""):
        dir_path = self._resolve_dir(directory)
        if not os.path.exists(dir_path):
            raise FileNotFoundError(f"No hay imágenes en la carpeta {dir_path}")

        files = self._list_files(dir_path, name_filter=name_filter)
        if not files:
            raise ValueError(f"No hay imágenes en la carpeta {dir_path}")

        total = len(files)
        if index < 0:
            idx = 0
        elif index >= total:
            idx = total - 1
        else:
            idx = index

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

        return (image_tensor, mask_tensor, base_filename)

    @classmethod
    def IS_CHANGED(cls, directory, index, name_filter=""):
        dir_path = cls._resolve_dir(directory)
        if not os.path.exists(dir_path):
            return f"{dir_path}|{index}|{name_filter}"

        files = cls._list_files(dir_path, name_filter=name_filter)
        target_mtime = ""
        if files:
            idx = 0 if index < 0 else (len(files) - 1 if index >= len(files) else index)
            target_path = os.path.join(dir_path, files[idx])
            target_mtime = str(os.path.getmtime(target_path))

        return f"{os.path.abspath(dir_path)}|{index}|{name_filter}|{len(files)}|{target_mtime}"

    @classmethod
    def VALIDATE_INPUTS(cls, directory, index, name_filter=""):
        if not directory:
            return "You must specify a directory."
        return True

