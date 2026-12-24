# 
# Created with the help of Gemini IA
#

from .chroma_3D import Chroma3DNode
from .folder_to_webp import FolderToWebpConverter
from .load_image_output_name import LoadImageOutputName
from .save_image_webp import SaveImageWebp
from .load_image_folder_output_names import LoadImageFolderOutputNames
from .load_image_folder_looper import LoadImageFolderLooper
from .load_image_by_index import BaoLoadImageByIndex
from .tiles_image import BaoSplitImageToTileList, BaoSplitImagebyRowsAndColumns, BaoImageMergeTileList, BaoMergeTilesFromFolder
from .multi_reroute import BaoReroute

WEB_DIRECTORY = "./web"

NODE_CLASS_MAPPINGS = {
    "Chroma3DNode": Chroma3DNode,
    "FolderToWebpConverter": FolderToWebpConverter,
    "LoadImageOutputName": LoadImageOutputName,
    "SaveImageWebp": SaveImageWebp,
    "LoadImageFolderOutputNames": LoadImageFolderOutputNames,
    "BaoSplitImageToTileList": BaoSplitImageToTileList,
    "BaoSplitImagebyRowsAndColumns": BaoSplitImagebyRowsAndColumns,
    "BaoImageMergeTileList": BaoImageMergeTileList,
    "BaoMergeTilesFromFolder": BaoMergeTilesFromFolder,
    "BaoReroute": BaoReroute,
    "LoadImageFolderLooper": LoadImageFolderLooper,
    "BaoLoadImageByIndex": BaoLoadImageByIndex,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Chroma3DNode": "Bao-Chroma3D 🍿️",
    "FolderToWebpConverter": "Bao-Folder to Webp Converter 📁️ -> 📷️",
    "LoadImageOutputName": "Bao-Load Image & Output Name 📁",
    "SaveImageWebp": "Bao-Save Image Webp 📷️",
    "LoadImageFolderOutputNames": "Bao-Load Image Folder & Output Names 📁",
    "BaoSplitImageToTileList": "Bao-Split Image into List of Tiles",
    "BaoSplitImagebyRowsAndColumns": "Bao-Split Image by Rows and Columns",
    "BaoImageMergeTileList": "Bao-Merge List of Tiles to Image",
    "BaoMergeTilesFromFolder": "Bao-Merge Tiles from Folder (Auto Grid)",
    "BaoReroute": "Bao-Reroute",
    "LoadImageFolderLooper": "Bao-Load Image Folder Looper 📁",
    "BaoLoadImageByIndex": "Bao-Load Image By Index 📁",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]

