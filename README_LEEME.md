
<p align="left">
    <a href="README.md">ENGLISH</a> ｜ ESPAÑOL
</p>


# COMFYUI-BAO-UTILITIES v0.21

Telegram group: https://t.me/iasenlocal

## INSTALACION
Pulsa el botón verde CODE para bajar el zip, extrae la carpeta y métela en */ComfyUI/custom_nodes/* (cámbiale el nombre para que no ponga "-main" al final.
  
Puedes bajarlo usando git, abre un terminal dentro de */ComfyUI/custom_nodes/* y escribe la orden:
  
```bash
git clone https://github.com/jmbbao/ComfyUI-Bao-Utilities.git
```

<br>

## LISTA DE NODOS
Como puedes ver en el fichero *__init__.py*  los nodos son:

<br>


## Bao-Split Image into List of Tiles
Trocea una imagen muy grande en trozos, 

Recomiendo usar 1024 x 1024 y 128 de overlap para tener la máxima velocidad y calidad.

Si la IA que usas soporta tamaños mayores prueba otros tamaños de tiles a ver si hacen el trabajo más rápido.

<br>

## Bao-Split Image by Rows and Columns
Trocea una imagen muy grande en trozos, 

Es igual que el anterior pero te permite indicar cuantos trozos quieres y generará los tamaños de tiles correctos.Más sencillo que el anterior pero igual resultado.

<br>

## Bao-Merge List of Tiles to Image
Reconstruye la imagen final con los trozos.

<br>

## Bao-Merge Tiles from Folder (Auto Grid)
Reconstruye la imagen a partir de los trozos que están en una carpeta.

<br>

## Bao-Reroute
A Multi Channel Reroute

La carpeta web/js/ tiene el script necesario para que al conectar una entrada en el nodo se cree una nueva entrada y una nueva salida

<br>

## Bao-Save Image Webp 📷️
Permite indicar una carpeta (que estára en /outputs).

Permite indicar un nombre de fichero en el que puedes enchufar la salida filename de los nodos que ves más abajo que leen imágenes de carpetas y dan el nombre (entre otras cosas) para ser usado por este.

Permite salvar a webp y salvar un fichero .json con el workflow.

<br>

## Bao-Folder to Webp Converter 📁️ -> 📷️
Le indicas una carpeta original con pngs con workflows y una carpeta destino, y convierte los png a webp creando  un fichero con el workflow también. Así podrás reducir el tamaño de tus carpetas con pngs con workflow.

<br>

## Bao-Chroma3D 🍿️
No finalizado aún falta añadir más cosas, pero ya funciona.

<br>

## Bao-Load Image & Output Name 📁
Lee una imagen y permite leer su nombre (que puedes enchufar en el campo filename del nodo "Bao-Save Image Webp 📷️" de esa forma la imagen que obtienes final tendrá el mismo nombre que la original. 

<br>

## Bao-Load Image Folder & Output Names 📁
Carga imágenes desde una carpeta y las entrega al workflow como una lista. El workflow trabajará sobre todas y al final escribirá todas las imágenes a la vez. Eso requiere mucha memoria RAM pues allí se va almacenando todo, así que no funcionará si son más de 15 imágenes (con 32 GB de RAM en el sistema). Para solucionarlo está el nodo: "Bao-Load Image Folder Looper 📁" que irá cargando una imagen y lanzando el workflow por lo que se irán escribiendo las imágenes en disco después de cada ejecución del workflow.

<br>

## Bao-Load Image Folder Looper 📁
Carga imágenes desde una carpeta y ejecuta el workflow y escribe la imagen resultante en disco antes de empezar con la siguiente imagen. Esto permite (al contrario que el nodo anterior (Bao-Load Image Folder & Output Names 📁), procesar muchas imágenes a la vez.

La carpeta web/js/ tiene el script necesario para ir ejecutando el workflow con cada imagen.

<br>

## Bao-Load Image By Index 📁
Es para usar con el nodo anterior "Bao-Load Image Folder Looper 📁" para poder cargar imágenes desde otra carpeta. Añade tantos de estos nodos como imágenes de diferentes carpetas necesites cargar. Necesita que le metas el index que sale del nodo "Bao-Load Image Folder Looper 📁"

<br>
