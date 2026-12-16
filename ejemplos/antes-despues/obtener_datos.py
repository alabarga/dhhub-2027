#!/usr/bin/env python3
"""Lista, para cada lugar, las versiones de Esri World Imagery Wayback con imagen
realmente distinta en ese punto, y la fecha de captura de cada imagen.

Solo biblioteca estándar. Uso: python3 obtener_datos.py  -> data/wayback.json
(si Python no encuentra certificados en macOS: SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py)
"""
import json, math, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

CONFIG = "https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"
TILEMAP = "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tilemap/{r}/{z}/{y}/{x}"

# id, nombre, municipio, grupo, lat, lon, zoom de vista
LUGARES = [
    ("cucharillas", "Ciénaga Las Cucharillas", "Cataño", "Corredor del Yaguazo", 18.4400, -66.1370, 15),
    ("pinones", "Bosque y Laguna de Piñones", "Loíza", "Corporación Piñones Se Integra (COPI)", 18.4420, -65.9480, 15),
    ("el-unico", "Playa El Único", "Dorado", "Chelonia (nidos de tinglar)", 18.4662, -66.2369, 16),
    ("cueva-indio", "Cueva del Indio", "Arecibo", "Murciélagos Beach Defenders / Campamento Murciélago", 18.4925, -66.6405, 17),
    ("cabachuelas", "Reserva Natural Las Cabachuelas", "Morovis", "Cabachuelas (CABACOOP)", 18.3473, -66.4532, 16),
    ("rincon", "Costa de Rincón (Balneario y Córcega)", "Rincón", "Erosión costera", 18.3330, -67.2525, 16),
]


def get_json(url, intentos=4, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "DHHub-ejemplos/1.0"})
    for i in range(intentos):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:  # red, 429 o 5xx transitorios: esperar y reintentar
            if i == intentos - 1 or getattr(e, "code", 500) < 429:
                raise
            time.sleep(5 * 2 ** i)


def tile(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def capture_date(rel, lat, lon, z):
    """Fecha de captura (SRC_DATE2) de la imagen visible en ese punto y zoom."""
    for layer in (23 - z, 22 - z):
        q = urllib.parse.urlencode({
            "geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
            "outFields": "SRC_DATE2,NICE_DESC,SRC_RES", "returnGeometry": "false", "f": "json"})
        try:
            feats = get_json(f"{rel['metadataLayerUrl']}/{layer}/query?{q}", intentos=2, timeout=20).get("features", [])
        except Exception:
            feats = []
        time.sleep(0.5)
        if feats:
            a = feats[0]["attributes"]
            d = a.get("SRC_DATE2")
            return {
                "captura": datetime.fromtimestamp(d / 1000, timezone.utc).strftime("%Y-%m-%d") if d else None,
                "fuente": a.get("NICE_DESC"), "resolucion_m": a.get("SRC_RES")}
    return {"captura": None, "fuente": None, "resolucion_m": None}


def main():
    cfg = get_json(CONFIG)
    rels = []
    for num, v in cfg.items():
        v = dict(v, num=int(num), fecha=v["itemTitle"].split("Wayback ")[1].rstrip(")"))
        rels.append(v)
    rels.sort(key=lambda r: r["fecha"], reverse=True)  # más reciente primero
    by_num = {r["num"]: r for r in rels}

    out = {"obtenido": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
           "total_versiones": len(rels), "lugares": []}
    for lid, nombre, muni, grupo, lat, lon, zoom in LUGARES:
        z = min(zoom + 1, 17)  # se comprueba un nivel más fino que la vista
        x, y = tile(lat, lon, z)
        versiones, i = [], 0
        while i < len(rels):
            tm = get_json(TILEMAP.format(r=rels[i]["num"], z=z, y=y, x=x))
            time.sleep(0.5)
            if not tm.get("data", [0])[0]:
                break
            src = by_num[tm.get("select", [rels[i]["num"]])[0]]
            versiones.append(src)
            print("  ", nombre, src["fecha"], flush=True)
            i = rels.index(src) + 1  # sigue con la versión anterior a la que aportó el mosaico
        lugar = {"id": lid, "nombre": nombre, "municipio": muni, "grupo": grupo,
                 "lat": lat, "lon": lon, "zoom": zoom, "versiones": []}
        for v in versiones:
            meta = capture_date(v, lat, lon, z)
            lugar["versiones"].append({"num": v["num"], "version": v["fecha"],
                                       "url": v["itemURL"], **meta})
        print(nombre, [(v["version"], v["captura"]) for v in lugar["versiones"]], flush=True)
        out["lugares"].append(lugar)

    Path(__file__).with_name("data").mkdir(exist_ok=True)
    Path(__file__).with_name("data").joinpath("wayback.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
