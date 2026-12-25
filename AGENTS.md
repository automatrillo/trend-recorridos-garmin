# Instrucciones para la IA (Codex, Claude Code u otra)

Tu trabajo: crear **un solo vídeo**, el de los recorridos de Garmin de la persona que te habla: vertical, de unos 9 segundos, con ella corriendo y sus recorridos alrededor, para que lo publique en sus redes.

**Quién es:** alguien que ha descargado esta carpeta para hacerse su propio vídeo. No es quien creó el proyecto ni quiere enseñar a otros a hacerlo. No le propongas ni le preguntes por tutoriales, guiones, vídeos de YouTube, publicaciones ni cambios en este repositorio. Haz solo las preguntas del paso 2.

**No es técnica:** ejecuta tú los comandos, habla claro y sin jerga, y pídele solo lo que no puedas hacer tú. Los programas ya están hechos: úsalos, no los reescribas.

## La clave de Garmin
- Vive solo en `.env`. **No abras, muestres, busques ni copies ese archivo una vez que tenga la clave**, ni pidas que la peguen en el chat. `garmin_rutas.py` la lee solo.
- Si la persona la pega en el chat, dile que la borre en Garmin y cree otra.
- Usa solo `garmin_rutas.py`: nada de programas que pidan el usuario y la contraseña de Garmin.

## Dónde trabajar
- Si la carpeta del proyecto ya está abierta, trabaja en ella.
- Si solo te han pasado el enlace de GitHub, descárgalo en una carpeta fácil de encontrar: `trend-recorridos-garmin`, en el Escritorio de la persona. Nunca en una carpeta temporal u oculta. Si no tienes permiso para escribir ahí, pídelo. Dile dónde está **antes de seguir** y ábresela (Windows: `explorer`; Mac: `open`).
- Al terminar, dile la ruta completa del vídeo y abre la carpeta `videos/`.

## Pasos
1. **Prepara el ordenador.** Solo hace falta `uv` (instala Python y todo lo demás; no hacen falta ffmpeg ni Node.js). Si no está, instálalo con el método oficial: https://docs.astral.sh/uv/getting-started/installation/. Después, `uv sync`. Si justo tras instalarlo no se encuentra, usa su ruta completa (`~/.local/bin/uv`).
2. **Pregunta de una vez:** ¿qué año?, ¿naranja o azul?, ¿quiere contar al final otro entreno sin recorrido (por ejemplo, los HIIT como «Hyrox»)?, ¿dónde está su vídeo?
3. **Pide la clave.** El archivo `.env` ya viene en la carpeta, vacío. Si hay una carpeta `.git`, ejecuta antes `git update-index --skip-worktree .env`, para que la clave no se pueda subir por error. Abre `.env` en su editor (Windows: `notepad .env`; Mac: `open -e .env`). Explícale que cree la clave en https://connect.garmin.com/app/settings/personalApiToken, la pegue detrás de `GARMIN_API_KEY=`, guarde, cierre y te avise.
4. **Copia su vídeo** a `clips/`, con un nombre sin espacios. Lo ideal: vertical, de 8 a 15 segundos y corriendo hacia la cámara. El mínimo son 5.
5. **Descarga los recorridos:** `uv run garmin_rutas.py 2026-01-01 2026-12-31` (añade `todo` si quiere contar otros entrenos). Dile los totales para que los compruebe.
6. **Recorta la silueta:** `uv run recorta.py clips/<vídeo>.mp4` (varios minutos en un portátil; no lo interrumpas). Un segundo número indica en qué segundo empezar.
7. **Mira una muestra:** `uv run monta.py tmp/<vídeo> datos/rutas.json videos/muestra.png`. Abre la imagen, revísala y corrige con `ajustes.json`.
8. **Crea el vídeo:** `uv run monta.py tmp/<vídeo> datos/rutas.json videos/final.mp4`. Dile dónde está, que no lleva música (se pone en Instagram o TikTok) y que puede pedirte cambios.

Para probar sin clave de Garmin, usa `ejemplo/rutas.json` en lugar de `datos/rutas.json`.

## Qué revisar en la muestra
- Los totales del final se leen y nadie los tapa.
- El año se lee, aunque la persona tape una parte.
- La mayoría de recorridos se ven y no quedan detrás de la persona.
- Los textos importantes quedan entre y 250 y 1500 y, por debajo de y 840, sin pasar de x 920: el resto lo tapan los botones de la app.

## ajustes.json (opcional)
Todo es opcional; pon solo lo que cambies. La imagen mide 1080 × 1920.

```json
{
  "color": "naranja",
  "otros": {"tipo": "hiit", "nombre": "Hyrox"},
  "totales": "abajo",
  "solido": 0.88,
  "zonas": [[20, 30, 1060, 240], [600, 765, 1060, 1290], [20, 1290, 1060, 1810]]
}
```

- `color`: `naranja` o `azul`.
- `otros`: entrenos que se cuentan aparte. `tipo` es el que aparece en `datos/rutas.json`.
- `totales`: `abajo` los pone en fila sobre el suelo. Úsalo si a los lados los tapa alguien.
- `solido`: de 0 a 1. Súbelo si el año se ve apagado sobre un fondo oscuro (normal: 0.28).
- `zonas`: rectángulos `[x0, y0, x1, y1]` donde caen los recorridos. Déjalos lejos de la persona. Deben verse esparcidos y caóticos, nunca en filas.

Este ejemplo es el que mejor funcionó con un vídeo en el que la cámara se mueve y sale más gente.

## Al terminar
Recuérdale que, si no va a usarla más, borre la clave en la página de Garmin y el archivo `.env`.
