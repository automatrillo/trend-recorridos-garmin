"""Descarga de Garmin los recorridos de un periodo → datos/rutas.json

  uv run garmin_rutas.py 2026-01-01 2026-12-31            # correr
  uv run garmin_rutas.py 2026-01-01 2026-12-31 todo       # además, el resto de actividades

Privacidad: se quita el principio y el final de cada recorrido y solo se guarda la FORMA de la línea,
sin coordenadas. Los archivos originales no se guardan. La clave la gestiona clave.py y nunca se muestra.
"""
import io, json, math, pathlib, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import clave

for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")  # que los acentos se vean bien en Windows
BASE = "https://personal.connectapi.garmin.com"
RECORTE = 200  # metros que se quitan en cada extremo
AQUI = pathlib.Path(__file__).parent


def pide(ruta, cab, metodo="GET", no_vale=()):
    try:
        with urlopen(Request(BASE + ruta, method=metodo, headers=cab), timeout=60) as r:
            return r.read()
    except HTTPError as e:
        if e.code in no_vale:
            return None
        sys.exit(f"Garmin responde {e.code} en {ruta.split('?')[0]}" + (" (¿clave caducada?)" if e.code in (401, 403) else ""))
    except (URLError, TimeoutError):
        sys.exit("No consigo conectar con Garmin. Comprueba internet y vuelve a probar.")


def canjea(clave_garmin):
    """Cambia la clave por un permiso temporal. Devuelve None si Garmin no la acepta."""
    t = pide("/personalapitoken-service/personal-api/personal-api-key/token", {"Authorization": "ApiKey " + clave_garmin, "Accept": "*/*"}, "POST", no_vale=(401, 403, 404))
    if t is None:
        return None
    t = t.decode()
    try:
        d = json.loads(t)
        return next(d[k] for k in ("access_token", "accessToken", "token", "bearerToken") if k in d)
    except (ValueError, TypeError, StopIteration):
        return t.strip().strip('"')


def token():
    if escrita := clave.del_archivo():
        return canjea(escrita) or sys.exit("Garmin no acepta la clave del archivo .env: puede estar caducada, borrada o mal copiada.")
    guardada = clave.guardada()
    if guardada and (t := canjea(guardada)):
        return t
    aviso = "La clave que tenías guardada ha caducado o ya no existe. Crea otra." if guardada else ""
    while True:
        print("Abro una ventana para que pegues tu clave de Garmin. Si no la ves, mira detrás de las demás.", flush=True)
        nueva = clave.pregunta(aviso)
        if not nueva:
            sys.exit("No has puesto la clave. Vuelve a ejecutarme cuando la tengas.")
        if t := canjea(nueva):
            clave.guarda(nueva)  # solo si funciona
            return t
        aviso = "Garmin no acepta esa clave. Cópiala entera y vuelve a pegarla, o crea otra."


def forma(puntos):
    """Lista de (lat, lon) en grados → línea de 0 a 1 sin coordenadas, o None si es muy corta."""
    if len(puntos) < 20:
        return None
    k = math.cos(math.radians(puntos[0][0]))
    xy = [((b - puntos[0][1]) * 111320 * k, -(a - puntos[0][0]) * 110540) for a, b in puntos]
    d = [0.0]
    for p, q in zip(xy, xy[1:]):
        d.append(d[-1] + math.dist(p, q))
    rec = min(RECORTE, d[-1] * 0.1)
    xy = [p for p, m in zip(xy, d) if rec <= m <= d[-1] - rec]
    if len(xy) < 10:
        return None
    x0, y0 = min(p[0] for p in xy), min(p[1] for p in xy)
    ancho, alto = max(p[0] for p in xy) - x0, max(p[1] for p in xy) - y0
    lado = max(ancho, alto)
    if lado < 30:  # cinta o GPS apagado
        return None
    paso = max(1, len(xy) // 160)
    return [[round((x - x0 + (lado - ancho) / 2) / lado, 4), round((y - y0 + (lado - alto) / 2) / lado, 4)] for x, y in xy[::paso]]


def main():
    from fitparse import FitFile
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ini, fin = sys.argv[1:3]
    todo = "todo" in sys.argv[3:]
    cab = {"Authorization": "Bearer " + token(), "Accept": "application/json"}
    lista, n = {}, 0
    while True:
        pag = json.loads(pide("/activitylist-service/activities/search/activities?" + urlencode({"start": n, "limit": 100, "startDate": ini, "endDate": fin}), cab))
        lista.update({a["activityId"]: a for a in pag})  # por identificador: sin repetidas
        n += len(pag)
        if len(pag) < 100:
            break
    tipo = lambda a: (a.get("activityType") or {}).get("typeKey", "")
    sel = sorted((a for a in lista.values() if todo or "running" in tipo(a)), key=lambda a: a["startTimeLocal"])

    def una(a):
        dentro = None
        if a.get("hasPolyline", True) and (a.get("distance") or 0) > 300:
            z = zipfile.ZipFile(io.BytesIO(pide(f"/download-service/files/activity/{a['activityId']}", {**cab, "Accept": "*/*"})))
            nombre = next((x for x in z.namelist() if x.lower().endswith(".fit")), None)
            if nombre:
                g = 180 / 2 ** 31
                pts = [(m.get_value("position_lat"), m.get_value("position_long")) for m in FitFile(io.BytesIO(z.read(nombre))).get_messages("record")]
                dentro = forma([(la * g, lo * g) for la, lo in pts if la is not None and lo is not None])
        return {"dia": a["startTimeLocal"][:10], "tipo": tipo(a), "km": round((a.get("distance") or 0) / 1000, 2), "segundos": round(a.get("duration") or 0), "desnivel": round(a.get("elevationGain") or 0), "linea": dentro}

    with ThreadPoolExecutor(4) as e:
        act = list(e.map(una, sel))
    (AQUI / "datos").mkdir(exist_ok=True)
    (AQUI / "datos/rutas.json").write_text(json.dumps({"titulo": ini[:4], "ejemplo": False, "actividades": act}, ensure_ascii=False), encoding="utf8")
    print(f"{len(act)} actividades, {sum(1 for a in act if a['linea'])} con recorrido, {sum(a['km'] for a in act):.0f} km")


if __name__ == "__main__":
    main()
