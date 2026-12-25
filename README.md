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

4. Pon tu clave de Garmin de una de las dos maneras de abajo. Lo más fácil: se abre una ventana, la pegas y pulsas Guardar.
5. Espera. Tu vídeo estará en la carpeta `videos`, con el nombre `final.mp4`. Míralo y pide cambios: «ponlo en azul».

## Tu clave de Garmin
Se crea en [la página de Garmin](https://connect.garmin.com/app/settings/personalApiToken). Elige cómo ponerla:

| | A. Ventana (recomendada) | B. Archivo `.env` |
|---|---|---|
| **Qué haces** | La pegas en la ventana que se abre sola | La pegas en `.env`, detrás de `GARMIN_API_KEY=`, y guardas |
| **Dónde queda** | En el almacén de contraseñas de tu ordenador | Escrita sin cifrar en esta carpeta |
| **Otros proyectos de Automatrillo** | La encuentran solos | Hay que volver a ponerla |

- **Nunca la pegues en el chat**, elijas la que elijas.
- **Ponle caducidad** al crearla.
- **En Mac,** la ventana puede ir seguida de un aviso: `python` quiere usar el Llavero. Es normal: pon la contraseña de tu Mac y pulsa «Permitir siempre».
- **En Mac no se ve el archivo `.env`:** pulsa `Cmd + Mayús + .` en la carpeta o pide a la IA que lo abra.
- **Si usas `.env`,** no compartas la carpeta con la clave dentro. Si además usas Git, ejecuta antes `git update-index --skip-worktree .env`.
- **Para borrarla,** dile a la IA «olvida mi clave de Garmin» y elimínala también en la página de Garmin.
- Esto evita despistes, pero no es infalible: los programas que ejecutas en tu ordenador, incluida la IA, podrían llegar a leerla. Si sospechas algo, bórrala en Garmin y deja de funcionar al momento.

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
