"""Vídeo → tmp/<nombre>/: fotogramas y silueta de las personas, con el final a cámara lenta (9,5 s en total).

  uv run recorta.py clips/mi-video.mp4 [segundo en el que empezar]
"""
import hashlib, pathlib, shutil, subprocess, sys
from urllib.request import urlopen
import cv2, imageio_ffmpeg, numpy as np, onnxruntime as ort

for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")  # que los acentos se vean bien en Windows
AQUI = pathlib.Path(__file__).parent
MODELO = AQUI / "modelos/rvm.onnx"  # Robust Video Matting, de PeterL1n (GPL-3.0): se descarga de su repositorio oficial
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
SHA = "88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828"
TOTAL = 9.5


def modelo():
    if not MODELO.exists():
        print("Descargando el modelo que recorta la silueta (15 MB, solo la primera vez)...", flush=True)
        with urlopen(URL, timeout=120) as r: b = r.read()
        if hashlib.sha256(b).hexdigest() != SHA: sys.exit("El modelo descargado no es el esperado: no lo uso.")
        MODELO.parent.mkdir(exist_ok=True); MODELO.write_bytes(b)
    return ort.InferenceSession(str(MODELO))


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    clip = pathlib.Path(sys.argv[1]); desde = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    if not clip.is_file(): sys.exit(f"No encuentro el vídeo {clip}")
    v = cv2.VideoCapture(str(clip))
    if not v.isOpened(): sys.exit(f"No puedo abrir {clip}: puede estar dañado o en un formato raro.")
    dura = v.get(cv2.CAP_PROP_FRAME_COUNT) / (v.get(cv2.CAP_PROP_FPS) or 30) - desde; v.release()
    if dura < 5: sys.exit(f"Quedan {max(0, dura):.1f} s de vídeo y hacen falta al menos 5 (mejor, de 8 a 15).")
    corte = min(5.4, dura * .72); lento = max(2, (TOTAL - corte) / (dura - corte))
    s = modelo(); dst = AQUI / "tmp" / clip.stem; shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
    f = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,split[a][b];[a]trim=0:{corte},setpts=PTS-STARTPTS,fps=30[x];"
         f"[b]trim={corte}:{corte + (TOTAL - corte) / lento},setpts={lento}*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1[y];[x][y]concat=n=2:v=1[v]")
    print("Preparando los fotogramas...", flush=True)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-ss", str(desde), "-i", str(clip), "-filter_complex", f, "-map", "[v]", "-q:v", "2", str(dst / "f%04d.jpg")], check=True)
    r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; fs = sorted(dst.glob("f*.jpg"))
    for i, p in enumerate(fs):
        x = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255
        _, a, *r = s.run(None, {"src": x, "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([0.5], np.float32)})
        cv2.imwrite(str(dst / f"m{p.stem[1:]}.png"), (a[0, 0] * 255).astype(np.uint8))
        if i % 60 == 0: print(f"Silueta: {i}/{len(fs)}", flush=True)
    print(f"{len(fs)} fotogramas en tmp/{clip.stem}")


if __name__ == "__main__":
    main()
