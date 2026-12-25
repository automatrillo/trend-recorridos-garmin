"""Clip recortado + recorridos → vídeo.

  uv run monta.py tmp/<clip> datos/rutas.json videos/muestra.png   # hoja con 8 fotogramas, para revisar (rápido)
  uv run monta.py tmp/<clip> datos/rutas.json videos/final.mp4     # el vídeo

Retoques en ajustes.json (opcional; ver AGENTS.md).
"""
import itertools, json, os, pathlib, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")  # que los acentos se vean bien en Windows
AQUI = pathlib.Path(__file__).parent
W, H, FPS = 1080, 1920, 30
AMARILLO, BLANCO = (255, 214, 51), (255, 255, 255)
COLOR = {"naranja": dict(num=(255, 92, 20), linea=(255, 92, 20), brillo=(0, 90, 60)), "azul": dict(num=(33, 86, 214), linea=(92, 152, 255), brillo=(60, 90, 41))}  # número, líneas y destello
DIBUJA, VUELA = 5.0, 5.9  # segundos: fin de los trazos y salida hacia el número
NUM = (330, 400)  # y y alto del número

def fuente(n, t): return ImageFont.truetype(str(AQUI / f"fuentes/{n}.ttf"), t)
def miles(n): return f"{n:,.0f}".replace(",", ".")
def suave(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def esparce(formas, semilla=4, zonas=None):
    """Coloca cada recorrido al azar, con tamaños distintos y sin que se toquen (contando sus km). Devuelve [(x, y, c)]."""
    zonas = zonas or [(20, 30, W - 20, 240), (20, 765, 270, 1810), (650, 765, W - 20, 1810)]  # arriba y a los lados; el centro es de la persona
    pesos = [(x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in zonas]
    for base in range(190, 40, -4):
        az = random.Random(semilla); puestos, sal = [], {}
        orden = sorted(range(len(formas)), key=lambda i: -formas[i][1] * formas[i][0]); tam = {i: base * az.uniform(.72, 1.35) for i in orden}
        for i in orden:
            c = tam[i]; dx, dy = formas[i]; e = min(.92 * c / dx, .72 * c / dy); w, h = max(dx * e, c * .5) / 2 + 7, dy * e / 2 + 7
            for _ in range(400):
                x0, y0, x1, y1 = az.choices(zonas, pesos)[0]
                if x1 - x0 < 2 * w or y1 - y0 < 2 * h + c * .24: continue
                x, y = az.uniform(x0 + w, x1 - w), az.uniform(y0 + h, y1 - h - c * .24); caja = (x - w, y - h, x + w, y + h + c * .24)
                if all(caja[2] < p[0] or caja[0] > p[2] or caja[3] < p[1] or caja[1] > p[3] for p in puestos): puestos.append(caja); sal[i] = (x, y, c); break
            else: break
        if len(sal) == len(formas): return [sal[i] for i in range(len(formas))]
    raise SystemExit("No caben todos los recorridos.")

def capa_texto(piezas):
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for s, x, y, f, anc in piezas: d.text((x, y), s, font=f, fill=255, anchor=anc)
    return np.asarray(im)

def pinta(im, mask, color, a=1.0):
    m = (mask.astype(np.float32) * (a / 255))[..., None]; im *= 1 - m; im += m * np.array(color, np.float32)

def difumina(m, sigma):  # a un cuarto de tamaño: igual de suave y mucho más rápido
    q = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.6, sigma / 4))
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
def sombra(im, mask, a=.6, k=13): im *= 1 - (difumina(mask, k / 2) * (a / 255))[..., None]

def prepara(datos):
    act = [a for a in datos["actividades"] if "running" in a["tipo"]]; otros = datos.get("ajustes", {}).get("otros") or {}; hy = [a for a in datos["actividades"] if a["tipo"] == otros.get("tipo")]; con = [a for a in act if a["linea"]]
    huecos = esparce([np.maximum(np.ptp(np.array(a["linea"]), 0), .01) for a in con], zonas=datos.get("ajustes", {}).get("zonas"))
    corte = sorted((a["km"] for a in con), reverse=True)[:3][-1] if len(con) > 5 else 1e9
    R = []
    for i, (a, (x, y, c)) in enumerate(zip(con, huecos)):
        q = np.array(a["linea"]); q -= (q.max(0) + q.min(0)) / 2; dx, dy = np.maximum(np.ptp(q, 0), .01)
        q *= min(.92 * c / dx, .72 * c / dy); alto = np.ptp(q, 0)[1]
        R.append(dict(p=q + [x, y], x=x, y=y, c=c, km=f"{a['km']:.1f}".replace(".", ",") + " km", top=a["km"] >= corte, t=.25 + (DIBUJA - 1.0) * i / max(1, len(con) - 1), ty=y + alto / 2 + 7 + c * .1))
    f = fuente("anton", 10); t = 10
    while fuente("anton", t).getlength(datos["titulo"]) < 960: t += 4
    f = fuente("anton", t); b = f.getbbox(datos["titulo"]); num = Image.new("L", (W, H))
    ImageDraw.Draw(num).text((W / 2 - (b[0] + b[2]) / 2, NUM[0] - b[1]), datos["titulo"], font=f, fill=255)
    return R, np.asarray(num), (NUM[0], NUM[0] + b[3] - b[1]), dict(km=sum(a["km"] for a in act), n=len(act), hy=len(hy), nom=otros.get("nombre", "").upper(), h=sum(a["segundos"] for a in act + hy) / 3600, d=sum(a["desnivel"] for a in act))

G = {}
def inicia(datos, carpeta, color="naranja"): cv2.setNumThreads(1); G["k"] = COLOR[color]; G["d"] = datos; G["c"] = pathlib.Path(carpeta); G["p"] = prepara(datos)

def cuadro(i):
    R, num, (y0, y1), T = G["p"]; t = (i - 1) / FPS
    bg = cv2.cvtColor(cv2.imread(str(G["c"] / f"f{i:04d}.jpg")), cv2.COLOR_BGR2RGB).astype(np.float32)
    per = cv2.imread(str(G["c"] / f"m{i:04d}.png"), 0).astype(np.float32)[..., None] / 255
    luz = cv2.GaussianBlur(bg.mean(2), (0, 0), 1.2) / 255
    im = bg * (.55 + .27 * suave((t - VUELA) / 1.2))  # más oscuro mientras hay líneas, para que se lean
    # Número: detrás de las ramas (donde el fondo es oscuro, el número también) y llenándose con los km
    av = suave((t - .25) / (DIBUJA - .25)) if t < DIBUJA else 1
    av = min(1, max(0, (t - .25) / (DIBUJA - .35)))
    golpe = max(0, 1 - abs(t - VUELA - .75) / .35)
    n = num
    if golpe: k = 1 + .05 * golpe; n = cv2.warpAffine(num, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, (y0 + y1) / 2 * (1 - k)]]), (W, H))
    ramas = np.clip((luz - .12) / .38, 0, 1)[..., None]; piso = G["d"].get("ajustes", {}).get("solido", .28); ramas = ramas * (1 - piso) + piso
    ys = np.arange(H, dtype=np.float32)[:, None]; ola = y1 + 12 - av * (y1 - y0 + 24) + 7 * np.sin(np.arange(W) / 75 + t * 5)[None] * (av < 1)
    lleno = np.clip(ys - ola, 0, 1)[..., None]
    color = np.array(BLANCO, np.float32) * (1 - lleno) + (np.array(G["k"]["num"], np.float32) + golpe * np.array(G["k"]["brillo"])) * lleno
    sombra(im, n, .45, 40); m = n.astype(np.float32)[..., None] / 255
    im = im * (1 - m) + color * ramas * m
    if golpe: im += (difumina(n, 28)[..., None] / 255) * np.array(G["k"]["num"]) * .7 * golpe
    # Recorridos
    capas = {False: np.zeros((H, W), np.uint8), True: np.zeros((H, W), np.uint8)}; puntas = np.zeros((H, W), np.uint8); et = {False: [], True: []}; F = lambda c: fuente("narrow", int(min(26, max(16, c * .17))))
    for j, r in enumerate(R):
        u = (t - r["t"]) / .75
        if u <= 0: continue
        p = r["p"]; v = min(1, max(0, (t - VUELA - .25 * (j % 9) / 9) / .5)) ** 2
        if v >= 1: continue
        q = p[:max(2, int(len(p) * suave(u)))]
        if v: q = q * (1 - v) + np.array([W / 2, (y0 + y1) / 2]) * v + (q - [r["x"], r["y"]]) * 0
        g = min(6, max(3, round(r["c"] / 24))) + r["top"]
        cv2.polylines(capas[r["top"]], [np.int32(q * 16)], False, 255, g, cv2.LINE_AA, 4)
        if u < 1: cv2.circle(puntas, tuple(np.int32(q[-1] * 16).tolist()), 7 * 16, 255, -1, cv2.LINE_AA, 4)
        if u > .6 and not v: et[r["top"]].append((r["km"], r["x"], r["ty"], F(r["c"]), "mm"))
    todo = cv2.max(capas[False], capas[True]); sombra(im, todo, .75, 9)
    pinta(im, capas[False], G["k"]["linea"]); pinta(im, capas[True], AMARILLO); pinta(im, puntas, BLANCO)
    for k, c in ((False, BLANCO), (True, AMARILLO)):
        if et[k]: mt = capa_texto(et[k]); sombra(im, mt, .8, 7); pinta(im, mt, c)
    # Totales a los lados, detrás de la persona
    lados = [(miles(T["n"]), "CARRERAS", 152, 860)] + ([(miles(T["hy"]), T["nom"], 815, 860)] if T["hy"] else []) + [(miles(T["h"]) + " h", "EN TOTAL" if T["hy"] else "CORRIENDO", 152, 1090), (miles(T["d"]) + " m", "SUBIDA", 815, 1090)]
    if G["d"].get("ajustes", {}).get("totales") == "abajo": lados = [(v, n, 490 + 215 * (j - (len(lados) - 1) / 2), 1350) for j, (v, n, _, _) in enumerate(lados)]  # en fila, sobre el suelo
    for j, (val, nom, x, y) in enumerate(lados):
        a = suave((t - VUELA - (.7 + j * .12 if G["d"].get("ajustes", {}).get("totales") == "abajo" else 1.0 + j * .22)) / .35)
        if a > 0:
            y += 40 * (1 - a); tf = 112
            while fuente("anton", tf).getlength(val) > 190: tf -= 4
            m1 = capa_texto([(val, x, y, fuente("anton", tf), "mm")]); m2 = capa_texto([(nom, x, y + 80, fuente("narrow", 40), "mm")])
            sombra(im, m1, .5 * a, 24); sombra(im, m2, .6 * a, 12); pinta(im, m1, BLANCO, a); pinta(im, m2, G["k"]["linea"], a)
    im = im * (1 - per) + bg * .96 * per  # la persona, por delante de todo
    mk = capa_texto([(miles(T["km"] * av) + " km", W / 2, 283, fuente("anton", 78), "mm")]); sombra(im, mk, .6, 18); pinta(im, mk, BLANCO)
    if G["d"].get("ejemplo"): me = capa_texto([("Datos de ejemplo", W / 2, 1465, fuente("narrow", 34), "mm")]); sombra(im, me, .7, 10); pinta(im, me, BLANCO, .85)
    return np.clip(im, 0, 255).astype(np.uint8).tobytes()

def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    carpeta, dat, sal = sys.argv[1:4]; datos = json.loads(pathlib.Path(dat).read_text(encoding="utf8")); n = len(list(pathlib.Path(carpeta).glob("f*.jpg")))
    aj = AQUI / "ajustes.json"
    if aj.exists(): datos["ajustes"] = json.loads(aj.read_text(encoding="utf-8-sig"))
    color = datos.get("ajustes", {}).get("color", "naranja")
    if color not in COLOR: sys.exit("Colores disponibles: " + ", ".join(COLOR))
    if not n: sys.exit(f"No hay fotogramas en {carpeta}: ejecuta antes recorta.py")
    if not any(a["linea"] and "running" in a["tipo"] for a in datos["actividades"]): sys.exit("No hay ninguna carrera con GPS en esos datos.")
    pathlib.Path(sal).parent.mkdir(parents=True, exist_ok=True)
    muestra = sal.lower().endswith(".png")
    cuales = [min(n, int(s * FPS)) for s in (1.5, 3.5, 5, 5.7, 6.3, 7, 8, 9.2)] if muestra else range(1, n + 1)
    nucleos = max(1, min(8, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(nucleos, initializer=inicia, initargs=(datos, carpeta, color)) as e:
        if muestra:
            hoja = Image.new("RGB", (4 * 480, 2 * 853))
            for j, b in enumerate(e.map(cuadro, cuales)): hoja.paste(Image.frombytes("RGB", (W, H), b).resize((480, 853)), (480 * (j % 4), 853 * (j // 4)))
            hoja.save(sal); print(sal); return
        ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", sal], stdin=subprocess.PIPE)
        it = iter(cuales)
        while lote := list(itertools.islice(it, nucleos * 4)):  # por lotes, para no llenar la memoria
            for b in e.map(cuadro, lote): ff.stdin.write(b)
        ff.stdin.close()
        if ff.wait(): sys.exit("ffmpeg no ha podido crear el vídeo.")
    print(sal, f"{n / FPS:.1f} s")


if __name__ == "__main__":
    main()
