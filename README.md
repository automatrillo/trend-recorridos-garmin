# Tu año corriendo, en un vídeo

El trend de Strava con todos tus recorridos del año alrededor, **con los datos de tu Garmin y sin pagar Strava**. Lo monta una IA en tu ordenador: tú no programas nada.

Esta carpeta es para que **te hagas tu propio vídeo**: dura unos 9 segundos y sales tú, con tus kilómetros y tus recorridos, listo para Instagram o TikTok.

Hecho por [Automatrillo](https://automatrillo.com).

## Qué necesitas
- Un reloj Garmin con tus carreras en Garmin Connect.
- **Codex** o **Claude Code** en el ordenador.
- Un vídeo tuyo vertical, de 8 a 15 segundos, corriendo hacia la cámara.

No hace falta instalar nada antes: la IA instala lo necesario.

## Cómo se hace
1. En esta página, pulsa **Code → Download ZIP** y descomprímelo.
2. Mete tu vídeo en esa carpeta.
3. En Codex o Claude Code, **abre esa carpeta** (no pegues solo el enlace de GitHub: luego cuesta encontrar los archivos) y escribe esto:

   > Lee AGENTS.md y crea mi vídeo del año con mis recorridos de Garmin. El vídeo en el que salgo corriendo está en esta carpeta. No soy técnico: hazlo tú todo y guíame paso a paso.

4. Cuando te lo pida, crea tu clave en [Garmin Connect](https://connect.garmin.com/app/settings/personalApiToken) y **pégala en el archivo `.env`**, detrás de `GARMIN_API_KEY=`. Ya está en la carpeta y la IA te lo abrirá. Guarda y dile «listo».
5. Espera. Tu vídeo estará en la carpeta `videos`, con el nombre `final.mp4`. Míralo y pide cambios: «ponlo en azul».

## Tu clave de Garmin
- **Nunca la pegues en el chat**, ni la enseñes a nadie. Va solo en `.env`, que se queda en tu ordenador.
- La IA tiene instrucciones de no abrir ese archivo, pero ninguna instrucción es una garantía total. Elige una duración corta y borra la clave al terminar.
- **Si usas Git o haces un fork:** antes de pegar la clave, ejecuta `git update-index --skip-worktree .env` para no subirla por error.
- Si crees que alguien la ha visto, bórrala en la misma página y crea otra.

## Tu privacidad
Los recorridos se descargan de Garmin a tu ordenador. Se quitan los primeros y los últimos 200 metros de cada uno (menos en los muy cortos) y solo se guarda el dibujo de la línea, sin coordenadas. **Ojo al publicarlo:** aunque no haya mapa, quien conozca tu zona podría reconocer la forma de un recorrido. Si una carrera pasa por tu casa a mitad de camino, ese tramo no se recorta.

Tu vídeo se procesa en tu ordenador, aunque la IA puede mirar algunos fotogramas para revisar el resultado.

## Si algo falla
- **Error 401 o 403:** la clave ha caducado o está mal copiada. Crea otra.
- **Falta un recorrido:** en cinta o en pista cubierta no hay GPS.
- **La silueta sale mal:** prueba con más luz y ropa que contraste con el fondo.
- **Otra cosa:** pega el error en el chat y dile «arréglalo».

## Antes de que preguntes
- **Está hecho con ayuda de IA**, y se nota: es un proyecto pequeño para un trend, no un programa profesional.
- **Probado en Windows.** En Mac y Linux debería funcionar, pero no lo hemos probado.
- **Con más de unas 200 carreras**, los recorridos salen muy pequeños y algunos sin sus kilómetros.
- ¿Ves un fallo o una mejora? Abre un *issue*: se agradece.

## Créditos y licencias
- La idea viene de un trend de Instagram: [@emil.enache](https://www.instagram.com/reel/DhWFslGp_GM/), que cita a @kalanasw.
- Código: licencia MIT. Letras Anton y Archivo Narrow: licencia OFL (en `fuentes/`).
- La silueta se recorta con [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting) (GPL-3.0). No va incluido: se descarga de su página la primera vez.
- Proyecto independiente, sin relación con Garmin ni con Strava.
