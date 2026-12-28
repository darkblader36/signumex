# Grupo Signumex: prototipo del sitio

Sitio estático con una estación de servicio en 3D (Three.js). No necesita compilarse: GitHub Pages sirve la raíz.

- Contenido editable: listas al inicio de `js/site.js` y textos en `index.html`.
- `node tools/empacar.js`: genera el sitio en un solo archivo.
- `node tools/capturas.js`: regenera las imágenes de `img/`.

Pemex y sus marcas pertenecen a Petróleos Mexicanos. Signumex y sus logotipos pertenecen a sus titulares.

## Dispensarios realistas (`dispensarios.html`)

Modelo, luz y sombras calculados en Blender (`pip install bpy`) y guardados en `3d/`. Los scripts están en `tools/realista` y usan la carpeta de trabajo indicada en `TRABAJO`:

1. `descargar.py`: cielo y texturas de Poly Haven (CC0); se ejecuta dentro de la carpeta de trabajo. El cielo en 4K se guarda como `sky4k.hdr`.
2. `graficas.js <TRABAJO>/dc`: gráficas y contornos.
3. `modelo.py`, `hornear.py uv`, `hornear.py pano`, `hornear.py <isla|techo|tienda|piso> <tamaño> <muestras>`.
4. `luz.py isla techo tienda piso`, `cielo.py`, `exportar.py`.
5. `comparar.js nuevo` y `comparar.js actual`: imágenes de comparación.
