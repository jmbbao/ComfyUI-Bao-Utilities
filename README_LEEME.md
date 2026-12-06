
<p align="left">
    <a href="README.md">ENGLISH</a> ｜ ESPAÑOL
</p>


# COMFYUI-BAO-UTILITIES v0.1

Telegram group: https://t.me/iasenlocal

# # INSTALACION
Pulsa el botón verde CODE para bajar el zip, extrae la carpeta y métela en */ComfyUI/custom_nodes/* (cámbiale el nombre para que no ponga "-main" al final.
  
Puedes bajarlo usando git, abre un terminal dentro de */ComfyUI/custom_nodes/* y escribe la orden:
  
```bash
git clone https://github.com/jmbbao/ComfyUI-Bao-Utilities.git
```

<br>

# # LISTA DE NODOS
Como puedes ver en el fichero *__init__.py*  los nodos son:

<br>


# # Bao-Split Image into List of Tiles
Trocea una imagen muy grande en trozos, 

Recomiendo usar 1024 x 1024 y 128 de overlap para tener la máxima velocidad y calidad.

Si la IA que usas soporta tamaños mayores prueba otros tamaños de tiles a ver si hacen el trabajo más rápido.

<br>

# # Bao-Split Image by Rows and Columns
Trocea una imagen muy grande en trozos, 

Es igual que el anterior pero te permite indicar cuantos trozos quieres y generará los tamaños de tiles correctos.Más sencillo que el anterior pero igual resultado.

<br>

# # Bao-Merge List of Tiles to Image
Reconstruye la imagen a partir de los trozos

<br>

# # Bao-Reroute
A Multi Channel Reroute

La carpeta web/js/ tiene el script necesario para que al conectar una entrada en el nodo se cree una nueva entrada y una nueva salida

<br>

# # Bao-Save Image Webp 📷️
Permite salvar a webp y generar fichero con workflow opcionalmente

<br>

# # Bao-Folder to Webp Converter 📁️ -> 📷️
Le indicas una carpeta original con pngs con workflows y una carpeta destino, y convierte los png a webp creando  un fichero con el workflow también. Así podrás reducir el tamaño de tus carpetas con pngs con workflow

<br>

# # Bao-Chroma3D 🍿️
No finalizado aún falta añadir más cosas, pero ya funciona

<br>

# # Bao-Load Image & Output Name 📁
No finalizado aún falta añadir más cosas, pero ya funciona

<br>

# # Bao-Load Image Folder & Output Names 📁
No finalizado aún falta añadir más cosas, pero ya funciona

<br>

