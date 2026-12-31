# Grupo Signumex: prototipo del sitio

Sitio estático con una estación de servicio en 3D (Three.js). No necesita compilarse: GitHub Pages sirve la raíz.

- Contenido editable: listas al inicio de `js/site.js` y textos en `index.html`.
- `node tools/empacar.js`: genera el sitio en un solo archivo.
- `node tools/capturas.js`: regenera las imágenes de `img/`.

Pemex y sus marcas pertenecen a Petróleos Mexicanos. Signumex y sus logotipos pertenecen a sus titulares.

## Zonas en 3D realista (`estacion.html`, `dispensarios.html`, `totem.html`, `faldon.html`, `logistics.html`)

- `js/zonas.js`: textos, medidas, botones y cámaras de cada zona. Aquí se edita el contenido.
- `js/visor3d.js`: motor 3D (giro, zoom, luz). `js/pagina3d.js`: botones y fichas. `css/visor.css`: estilos.
- El tótem y el faldón comparten la escena exterior (`3d/exterior.glb`). Los precios y el número de estación son de muestra.

- Recorrido a pie (`estacion.html?recorrido`): `js/recorrido.js`; el camino, las paradas y los muros están en el campo `pie` de `js/zonas.js`.
- Los archivos terminados en `-m` son versiones chicas para celular. Con `?ligero` la página usa texturas a la mitad; se activa sola si el teléfono se queda sin memoria.

Antes de publicar cambios: `python3 tools/version.py` (evita que los navegadores usen copias viejas de css y js).

### Día y noche

El botón «Ver de noche» (o `?noche` en la dirección) cambia los mapas de luz (`luz-n-…`), los reflejos (`reflejos-n…`) y el cielo (`cielo-noche.jpg`). Esos archivos solo se descargan al pedir la noche. La elección se recuerda entre páginas. Lo que se enciende está en `LUCES` (`js/visor3d.js`) y en `tools/realista/noche.py`; la fila «De noche» de cada ficha es el campo `l` de `js/zonas.js`.

Para recalcular la noche: `cielo_noche.py`, `noche.py`, `NOCHE=1 hornear.py <grupo> <tamaño> <muestras>` y `pano` por cada `ESCENA` (`est`, `ext`, `log`, `plz`), `luz.py n-<grupo>` y `cielo.py noche`.

### Cómo se generan

Modelo, luz y sombras calculados en Blender (`pip install bpy`) y guardados en `3d/`. Los scripts están en `tools/realista` y usan la carpeta de trabajo indicada en `TRABAJO`:

1. `descargar.py`: cielo y texturas de Poly Haven (CC0); se ejecuta dentro de la carpeta de trabajo. El cielo en 4K se guarda como `sky4k.hdr`.
2. `graficas.js <TRABAJO>/dc`: gráficas y contornos.
3. `modelo.py`, `hornear.py uv`, `hornear.py pano`, `hornear.py <isla|techo|tienda|piso> <tamaño> <muestras>`.
4. `luz.py isla techo tienda piso`, `cielo.py`, `exportar.py`.
5. Exterior: `contornos.js <TRABAJO>/dc`, `tabletas.py manual.pdf`, `exterior.py`; después, con `ESCENA=ext`, `hornear.py uv`, `hornear.py pano`, `hornear.py <techo|totem|tienda|jardin|pintura|patio|calle> …`, `luz.py ext-<grupo>`, `exportar.py` y `aligerar.mjs`.
6. Camión de Logistics: `rotulos.js <TRABAJO>/dc`, `camion.py`; después, con `ESCENA=log`, `hornear.py uv`, `hornear.py <sombra|sombra0|rotulo|tractor|remolque> …`, `hornear.py pano`, `luz.py log-sombra log-rotulo log-tractor log-remolque`, `cielo.py`, `exportar.py` y `aligerar.mjs`. Lleva solo el logotipo de Signumex Logistics.
7. Estación completa: `plaza.py` (medidas del plano de conjunto; tienda OXXO y oficinas según la fachada y plantas del plano 2; antes, `oxxo.py logo.svg <TRABAJO>/dc` para el logotipo y los productos de muestra; `ofitex.py <TRABAJO>/dc` para las texturas de `oficinas.py` (interior de oficinas; `SOLO=oficinas` lo arma aparte para revisarlo, y sus muros van en `js/oficinas-muros.js`); piedras `stone_tile_wall` y `granite_tile` de Poly Haven); después, con `ESCENA=plz`, los mismos pasos: `hornear.py uv`, cada grupo y `pano`, `luz.py plz-<grupo>`, `cielo.py`, `exportar.py` y `aligerar.mjs`.
   `descarga.py` (después de `hornear.py uv` y antes de `noche.py`) pone el camión en el área de descarga; se hornean también `tractor`, `remolque` y `rotulo`.
8. `comparar.js nuevo` y `comparar.js actual`: imágenes de comparación.
