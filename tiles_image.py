# 
# Created with the help of Gemini IA
# Bao-Split Image into List of Tiles
# Bao-Merge List of Tiles to Image
# 

import os
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageOps
from comfy_api.latest import IO
import torch
import torch.nn.functional as F


MAX_RESOLUTION = 32768


class BaoSplitImageToTileList(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BaoSplitImageToTileList",
            category="Bao/image",
            search_aliases=["bao split", "split image", "tile image", "slice image"],
            display_name="Bao-Split Image into List of Tiles",
            description="Splits an image into a list of tiles with exact pixel dimensions and overlap.",
            inputs=[
                IO.Image.Input("image"),
                IO.Int.Input("tile_width", default=1024, min=64, max=MAX_RESOLUTION, step=8),
                IO.Int.Input("tile_height", default=1024, min=64, max=MAX_RESOLUTION, step=8),
                IO.Int.Input("overlap", default=128, min=0, max=4096, step=8),
            ],
            outputs=[
                IO.Image.Output("tiles", is_output_list=True),
                IO.Int.Output("orig_width"),
                IO.Int.Output("orig_height"),
                IO.Int.Output("tile_width_out"),
                IO.Int.Output("tile_height_out"),
                IO.Int.Output("overlap_out"),
            ],
        )

    @staticmethod
    def get_grid_coords(width, height, tile_width, tile_height, overlap):
        coords = []
        eff_tile_w = min(tile_width, width)
        eff_tile_h = min(tile_height, height)

        stride_x = max(1, eff_tile_w - min(overlap, eff_tile_w - 1))
        stride_y = max(1, eff_tile_h - min(overlap, eff_tile_h - 1))

        y = 0
        while y < height:
            y_end = min(y + eff_tile_h, height)
            y_start = max(0, y_end - eff_tile_h)

            x = 0
            while x < width:
                x_end = min(x + eff_tile_w, width)
                x_start = max(0, x_end - eff_tile_w)

                coords.append((x_start, y_start, x_end, y_end))

                if x_end >= width:
                    break
                x += stride_x

            if y_end >= height:
                break
            y += stride_y

        return coords

    @classmethod
    def execute(cls, image, tile_width, tile_height, overlap):
        b, h, w, c = image.shape
        coords = cls.get_grid_coords(w, h, tile_width, tile_height, overlap)

        output_list = []
        for (x_start, y_start, x_end, y_end) in coords:
            tile = image[:, y_start:y_end, x_start:x_end, :].clone()
            output_list.append(tile)

        return IO.NodeOutput(output_list, w, h, tile_width, tile_height, overlap)


class BaoSplitImagebyRowsAndColumns(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BaoSplitImagebyRowsAndColumns",
            category="Bao/image",
            search_aliases=["bao split", "split rows columns", "tile grid", "slice image"],
            display_name="Bao-Split Image by Rows and Columns",
            description="Splits an image into a grid of tiles by rows and columns with overlap, snapping tile dimensions to multiples of 32.",
            inputs=[
                IO.Image.Input("image"),
                IO.Int.Input("columns", default=3, min=1, max=64, step=1),
                IO.Int.Input("rows", default=3, min=1, max=64, step=1),
                IO.Int.Input("overlap", default=128, min=0, max=4096, step=8),
            ],
            outputs=[
                IO.Image.Output("tiles", is_output_list=True),
                IO.Int.Output("orig_width"),
                IO.Int.Output("orig_height"),
                IO.Int.Output("tile_width_out"),
                IO.Int.Output("tile_height_out"),
                IO.Int.Output("overlap_out"),
            ],
        )

    @staticmethod
    def _snap_to_multiple_of_32(value, max_dim):
        # Redondea al múltiplo de 32 más cercano (mínimo 32 y sin superar max_dim si es posible)
        snapped = int(round(value / 32.0)) * 32
        snapped = max(32, snapped)
        if max_dim >= 32 and snapped > max_dim:
            snapped = max(32, (max_dim // 32) * 32)
        return snapped

    @classmethod
    def calc_tile_dimensions(cls, width, height, columns, rows, overlap):
        # Con N segmentos y solapamiento O: total ≈ N * tile - (N - 1) * O
        raw_tile_w = (width + max(0, columns - 1) * overlap) / max(1, columns)
        raw_tile_h = (height + max(0, rows - 1) * overlap) / max(1, rows)

        tile_w = cls._snap_to_multiple_of_32(raw_tile_w, width)
        tile_h = cls._snap_to_multiple_of_32(raw_tile_h, height)
        return tile_w, tile_h

    @classmethod
    def execute(cls, image, columns, rows, overlap):
        b, h, w, c = image.shape
        tile_w, tile_h = cls.calc_tile_dimensions(w, h, columns, rows, overlap)
        coords = BaoSplitImageToTileList.get_grid_coords(w, h, tile_w, tile_h, overlap)

        output_list = []
        for (x_start, y_start, x_end, y_end) in coords:
            tile = image[:, y_start:y_end, x_start:x_end, :].clone()
            output_list.append(tile)

        return IO.NodeOutput(output_list, w, h, tile_w, tile_h, overlap)


class BaoImageMergeTileList(IO.ComfyNode):
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BaoImageMergeTileList",
            display_name="Bao-Merge List of Tiles to Image",
            category="Bao/image",
            search_aliases=["bao merge", "merge tiles", "stitch image"],
            is_input_list=True,
            inputs=[
                IO.Image.Input("image_list"),
                IO.Int.Input("final_width", default=5760, min=64, max=MAX_RESOLUTION),
                IO.Int.Input("final_height", default=3232, min=64, max=MAX_RESOLUTION),
                IO.Int.Input("tile_width", default=1024, min=64, max=MAX_RESOLUTION),
                IO.Int.Input("tile_height", default=1024, min=64, max=MAX_RESOLUTION),
                IO.Int.Input("overlap", default=128, min=0, max=4096),
                IO.Combo.Input("blend_mode", options=["cosine", "linear"], default="cosine"),
                IO.Float.Input("feather_strength", default=1.0, min=0.0, max=1.0, step=0.05),
            ],
            outputs=[
                IO.Image.Output("image", is_output_list=False),
            ],
        )

    @staticmethod
    def build_tile_mask(
        region_h,
        region_w,
        x_start,
        y_start,
        x_end,
        y_end,
        canvas_w,
        canvas_h,
        ovlp,
        blend_mode,
        feather_strength,
        device,
        dtype,
    ):
        y_mask = torch.ones(region_h, device=device, dtype=dtype)
        x_mask = torch.ones(region_w, device=device, dtype=dtype)

        if ovlp > 0 and feather_strength > 0.0:
            def make_ramp(length):
                if blend_mode == "cosine":
                    t = torch.linspace(0.0, 1.0, length + 2, device=device, dtype=dtype)[1:-1]
                    ramp = 0.5 * (1.0 - torch.cos(math.pi * t))
                else:
                    ramp = torch.linspace(0.0, 1.0, length + 2, device=device, dtype=dtype)[1:-1]
                return torch.lerp(torch.ones_like(ramp), ramp, feather_strength)

            # Solo difuminar los lados internos (donde hay otro trozo adyacente), nunca el borde exterior
            if y_start > 0:
                fade_top = min(ovlp, region_h)
                y_mask[:fade_top] = torch.minimum(y_mask[:fade_top], make_ramp(fade_top))
            if y_end < canvas_h:
                fade_bottom = min(ovlp, region_h)
                y_mask[-fade_bottom:] = torch.minimum(
                    y_mask[-fade_bottom:], torch.flip(make_ramp(fade_bottom), dims=[0])
                )

            if x_start > 0:
                fade_left = min(ovlp, region_w)
                x_mask[:fade_left] = torch.minimum(x_mask[:fade_left], make_ramp(fade_left))
            if x_end < canvas_w:
                fade_right = min(ovlp, region_w)
                x_mask[-fade_right:] = torch.minimum(
                    x_mask[-fade_right:], torch.flip(make_ramp(fade_right), dims=[0])
                )

        mask = (y_mask.unsqueeze(1) * x_mask.unsqueeze(0)).unsqueeze(0).unsqueeze(-1)
        return torch.clamp(mask, min=1e-4)

    @classmethod
    def execute(
        cls,
        image_list,
        final_width,
        final_height,
        tile_width,
        tile_height,
        overlap,
        blend_mode,
        feather_strength,
    ):
        w = final_width[0]
        h = final_height[0]
        t_w = tile_width[0]
        t_h = tile_height[0]
        ovlp = overlap[0]
        mode = blend_mode[0]
        feather = feather_strength[0]

        first_tile = image_list[0]
        b, _, _, c = first_tile.shape
        device = first_tile.device
        dtype = first_tile.dtype

        coords = BaoSplitImageToTileList.get_grid_coords(w, h, t_w, t_h, ovlp)

        canvas = torch.zeros((b, h, w, c), device=device, dtype=dtype)
        weights = torch.zeros((b, h, w, 1), device=device, dtype=dtype)

        for i, (x_start, y_start, x_end, y_end) in enumerate(coords):
            if i >= len(image_list):
                break

            tile = image_list[i].to(device=device, dtype=dtype)
            region_h = y_end - y_start
            region_w = x_end - x_start

            # Si el modelo alteró ligeramente la resolución del trozo, reescalar al tamaño exacto de su celda
            if tile.shape[1] != region_h or tile.shape[2] != region_w:
                tile_nchw = tile.permute(0, 3, 1, 2)
                tile_resized = F.interpolate(
                    tile_nchw, size=(region_h, region_w), mode="bilinear", align_corners=False
                )
                tile = tile_resized.permute(0, 2, 3, 1)

            weight_mask = cls.build_tile_mask(
                region_h=region_h,
                region_w=region_w,
                x_start=x_start,
                y_start=y_start,
                x_end=x_end,
                y_end=y_end,
                canvas_w=w,
                canvas_h=h,
                ovlp=ovlp,
                blend_mode=mode,
                feather_strength=feather,
                device=device,
                dtype=dtype,
            )

            canvas[:, y_start:y_end, x_start:x_end, :] += tile * weight_mask
            weights[:, y_start:y_end, x_start:x_end, :] += weight_mask

        merged_image = canvas / torch.clamp(weights, min=1e-4)
        merged_image = torch.clamp(merged_image, 0.0, 1.0)

        return IO.NodeOutput(merged_image)


class BaoMergeTilesFromFolder(IO.ComfyNode):
    IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="BaoMergeTilesFromFolder",
            display_name="Bao-Merge Tiles from Folder (Auto Grid)",
            category="Bao/image",
            search_aliases=["bao merge", "merge folder", "stitch tiles", "columns overlap"],
            description="Loads tiles from a folder sorted alphabetically ascending, infers tile sizes, and reconstructs the image using columns and pixel overlap.",
            inputs=[
                IO.String.Input("folder_path", default="", multiline=False),
                IO.Int.Input("columns", default=3, min=1, max=64, step=1),
                IO.Int.Input("overlap", default=128, min=0, max=4096, step=8),
                IO.Combo.Input("blend_mode", options=["cosine", "linear"], default="cosine"),
                IO.Float.Input("feather_strength", default=1.0, min=0.0, max=1.0, step=0.05),
                IO.Combo.Input("device", options=["auto", "cpu", "cuda"], default="auto"),
            ],
            outputs=[
                IO.Image.Output("image", is_output_list=False),
                IO.Int.Output("reconstructed_width"),
                IO.Int.Output("reconstructed_height"),
                IO.Int.Output("tile_count"),
            ],
        )

    @classmethod
    def _resolve_device(cls, requested: str) -> torch.device:
        if requested == "cpu":
            return torch.device("cpu")
        if requested == "cuda":
            return torch.device("cuda" if torch.cuda.is_available() else "cpu")
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")

    @classmethod
    def _load_image_tensor(cls, path: Path) -> torch.Tensor:
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            arr = np.asarray(img, dtype=np.float32) / 255.0
        return torch.from_numpy(arr).unsqueeze(0)  # [1, H, W, 3]

    @classmethod
    def execute(cls, folder_path, columns, overlap, blend_mode, feather_strength, device="auto"):
        folder = Path(folder_path.strip())
        if not folder.exists() or not folder.is_dir():
            raise ValueError(f"La carpeta no existe o no es válida: {folder_path}")

        files = sorted(
            (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in cls.IMAGE_EXTENSIONS),
            key=lambda p: p.name.lower(),
        )
        if not files:
            raise ValueError(f"No se encontraron imágenes en: {folder_path}")

        num_tiles = len(files)
        rows = math.ceil(num_tiles / columns)
        target_device = cls._resolve_device(device)
        dtype = torch.float32

        # Primera pasada ligera: solo dimensiones por cabecera (sin mantener tensores en RAM)
        tile_sizes = []
        col_widths = [0] * columns
        row_heights = [0] * rows
        for idx, path in enumerate(files):
            with Image.open(path) as img:
                img = ImageOps.exif_transpose(img)
                tw, th = img.size
            r, c = divmod(idx, columns)
            tile_sizes.append((tw, th))
            col_widths[c] = max(col_widths[c], tw)
            row_heights[r] = max(row_heights[r], th)

        x_positions = [0]
        for c in range(columns - 1):
            stride_x = max(1, col_widths[c] - min(overlap, col_widths[c] - 1))
            x_positions.append(x_positions[-1] + stride_x)

        y_positions = [0]
        for r in range(rows - 1):
            stride_y = max(1, row_heights[r] - min(overlap, row_heights[r] - 1))
            y_positions.append(y_positions[-1] + stride_y)

        canvas_w = max(x_positions[i % columns] + tile_sizes[i][0] for i in range(num_tiles))
        canvas_h = max(y_positions[i // columns] + tile_sizes[i][1] for i in range(num_tiles))

        def run_merge(active_device: torch.device):
            canvas = torch.zeros((1, canvas_h, canvas_w, 3), device=active_device, dtype=dtype)
            weights = torch.zeros((1, canvas_h, canvas_w, 1), device=active_device, dtype=dtype)

            for idx, path in enumerate(files):
                r, c = divmod(idx, columns)
                tile = cls._load_image_tensor(path).to(device=active_device, dtype=dtype)
                _, region_h, region_w, _ = tile.shape

                x_start = x_positions[c]
                y_start = y_positions[r]
                x_end = x_start + region_w
                y_end = y_start + region_h

                weight_mask = BaoImageMergeTileList.build_tile_mask(
                    region_h=region_h,
                    region_w=region_w,
                    x_start=x_start,
                    y_start=y_start,
                    x_end=x_end,
                    y_end=y_end,
                    canvas_w=canvas_w,
                    canvas_h=canvas_h,
                    ovlp=overlap,
                    blend_mode=blend_mode,
                    feather_strength=feather_strength,
                    device=active_device,
                    dtype=dtype,
                )

                canvas[:, y_start:y_end, x_start:x_end, :] += tile * weight_mask
                weights[:, y_start:y_end, x_start:x_end, :] += weight_mask
                del tile, weight_mask

            merged = torch.clamp(canvas / torch.clamp(weights, min=1e-4), 0.0, 1.0)
            return merged.cpu()

        try:
            merged_cpu = run_merge(target_device)
        except torch.cuda.OutOfMemoryError:
            if target_device.type != "cuda":
                raise
            torch.cuda.empty_cache()
            merged_cpu = run_merge(torch.device("cpu"))

        return IO.NodeOutput(merged_cpu, canvas_w, canvas_h, num_tiles)

