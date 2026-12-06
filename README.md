
<p align="left">
    ENGLISH ｜ <a href="README_LEEME.md">ESPAÑOL</a>
</p>


# COMFYUI-BAO-UTILITIES v0.1

# # INSTALLATION
Click the green CODE button to download the zip file, extract the folder, and place it into */ComfyUI/custom_nodes/* (rename it so that it doesn't have "-main" at the end).

Alternatively, you can download it using git; open a terminal inside */ComfyUI/custom_nodes/* and enter the following command:
  
```bash
git clone https://github.com/jmbbao/ComfyUI-Bao-Utilities.git
```

<br>

# # LIST OF NODES
As you can see in the *__init__.py* file, the nodes are:

<br>

# # Bao-Split Image into List of Tiles
Splits a very large image into smaller pieces.

I recommend using 1024 x 1024 with an overlap of 128 for the best balance of speed and quality. 

If the AI ​​you are using supports larger dimensions, try different tile sizes to see if they speed up the process.

<br>

# # Bao-Split Image by Rows and Columns
Splits a very large image into smaller pieces.

Similar to the previous option, but it allows you to specify the number of pieces you want, and it will automatically calculate the correct tile dimensions. Simpler than the previous method, but yields the same result.

<br>

# # Bao-Merge List of Tiles to Image
Reconstructs the image from the individual pieces.

<br>

# # Bao-Reroute
Multi-Channel Reroute.

The web/js/ folder contains the script required to create a new input and a new output when connecting something.

<br>

##Bao-Save Image Webp 📷️
Allows you to save images in WebP format and optionally save a file with the workflow.

<br>

# # Bao-Folder to Webp Converter 📁️ -> 📷️
You specify a source folder containing PNGs with workflows and a destination folder. 

It converts the PNGs to WebP format, and creaes a json file too with the workflow. 

This allows you to reduce the size of folders containing PNGs with workflows.

<br>

# # Bao-Chroma3D 🍿️
Not yet finished, more features will be added, but it already works.

<br>

# # Bao-Load Image & Output Name 📁
Not yet finished, more features will be added, but it already works.

<br>

##Bao-Load Image Folder & Output Names 📁
Not yet finished, more features will be added, but it already works.

<br>


