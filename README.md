
<p align="left">
    ENGLISH ｜ <a href="README_LEEME.md">ESPAÑOL</a>
</p>


# COMFYUI-BAO-UTILITIES v0.21

## INSTALLATION
Click the green CODE button to download the zip file, extract the folder, and place it into */ComfyUI/custom_nodes/* (rename it so that it doesn't have "-main" at the end).

Alternatively, you can download it using git; open a terminal inside */ComfyUI/custom_nodes/* and enter the following command:
  
```bash
git clone https://github.com/jmbbao/ComfyUI-Bao-Utilities.git
```

<br>

## LIST OF NODES
As you can see in the *__init__.py* file, the nodes are:

<br>

## Bao-Split Image into List of Tiles
Splits a very large image into smaller pieces.

I recommend using 1024 x 1024 with an overlap of 128 for the best balance of speed and quality. 

If the AI ​​you are using supports larger dimensions, try different tile sizes to see if they speed up the process.

<br>

## Bao-Split Image by Rows and Columns
Splits a very large image into smaller pieces.

Similar to the previous option, but it allows you to specify the number of pieces you want, and it will automatically calculate the correct tile dimensions. Simpler than the previous method, but yields the same result.

<br>

## Bao-Merge List of Tiles to Image
Reconstructs the final image from the individual pieces.

<br>

## Bao-Merge Tiles from Folder (Auto Grid)
Reconstructs the image from images stored in a folder.

<br>

## Bao-Reroute
Multi-Channel Reroute.

The web/js/ folder contains the script required to create a new input and a new output when connecting something.

<br>

##Bao-Save Image Webp 📷️
Allows you to specify a folder (which will be located in /outputs).

Allows you to specify a filename, which can be linked to the "filename" output of the nodes shown below—nodes that read images from folders and provide the filename (among other data) for use here.

Allows you to save in WebP format and export a .json file containing the workflow.

<br>

## Bao-Folder to Webp Converter 📁️ -> 📷️
You specify a source folder containing PNGs with embedded workflows, as well as a destination folder; it then converts the PNGs to WebP format, while also preserving the workflow in a separate file. This allows you to reduce the size of your folders containing PNGs with workflows.

<br>

## Bao-Chroma3D 🍿️
Not yet finished, more features will be added, but it already works.

<br>

## Bao-Load Image & Output Name 📁
It reads an image and allows you to retrieve its name (which you can then plug into the `filename` field of the "Bao-Save Image Webp 📷️" node); this ensures that the final image you obtain has the same name as the original.

<br>

## Bao-Load Image Folder & Output Names 📁
Loads images from a folder and delivers them to the workflow as a list. The workflow will work on all of them and in the end it will write all the images at the same time. That requires a lot of RAM since everything is stored there, so it will not work if there are more than 15 images (with 32 GB of RAM in the system). To solve this there is the node: "Bao-Load Image Folder Looper 📁" which will load an image and launch the workflow so the images will be written to disk after each execution of the workflow.

<br>

## Bao-Load Image Folder Looper 📁
It loads images from a folder, executes the workflow, and writes the resulting image to disk before moving on to the next image. This allows for the processing of many images at once (unlike the previous node "Bao-Load Image Folder & Output Names 📁").

The web/js/ folder contains the script needed to execute the workflow for each image.

<br>

## Bao-Load Image By Index 📁
This is intended for use with the preceding node, "Bao-Load Image Folder Looper 📁," to allow for loading images from a different folder. Add as many of these nodes as you need in order to load images from various folders. You must connect the index output from the "Bao-Load Image Folder Looper 📁" node to it.

<br>
