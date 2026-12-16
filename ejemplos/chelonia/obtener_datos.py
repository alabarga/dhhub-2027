#!/usr/bin/env python3
"""Descarga los nidos de la temporada 2024 de Chelonia (Proyecto Tinglar Dorado)
desde la API REST pública de ArcGIS y guarda un GeoJSON limpio en data/.

Uso: python3 obtener_datos.py   (solo biblioteca estándar)
(Si Python no encuentra certificados SSL: SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py)
Panel original: https://www.arcgis.com/apps/dashboards/dde152ee99174925ad3a11bcd3b31ff1
"""
import json, pathlib, urllib.request
from datetime import datetime, timezone

# Capa "Nidos 2024_results" (item e96e13a0117f45b58b3ef78b5cc49f62), capa 0
SERVICE = ("https://services7.arcgis.com/UYKYfPzPJ1W9N3LP/arcgis/rest/services/"
           "survey123_f505142aeed646faaaf3f0a55423e891_results/FeatureServer/0")
# campo original -> campo limpio (voluntarios y metadatos de edición se descartan)
FIELDS = {"objectid": "id", "nido": "nido", "_area": "area", "tipo_de_reporte": "tipo",
          "fecha": "fecha", "field_36": "mes", "nest_success": "estado",
          "hatching_success": "exito", "vivas": "vivas", "cascarones": "cascarones",
          "fecha_de_eclosi_n": "eclosion", "medida_de_la_huella": "huella",
          "observaciones": "obs"}


def day(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).date().isoformat() if ms else None


def clean(f):
    p = {new: f["properties"].get(old) for old, new in FIELDS.items()}
    p["fecha"], p["eclosion"] = day(p["fecha"]), day(p["eclosion"])
    p["mes"] = (p["mes"] or "").split(". ")[-1] or None   # "3. Marzo" -> "Marzo"
    if p["exito"] is not None:
        p["exito"] = round(p["exito"], 1)
    if p["obs"]:
        p["obs"] = p["obs"].strip()
    lon, lat = f["geometry"]["coordinates"][:2]
    return {"type": "Feature", "properties": p,
            "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]}}


url = SERVICE + "/query?where=1%3D1&outFields=*&orderByFields=fecha&f=geojson"
with urllib.request.urlopen(url, timeout=60) as r:
    raw = json.load(r)
feats = [clean(f) for f in raw["features"] if f.get("geometry")]
out = pathlib.Path(__file__).parent / "data" / "nidos_2024.geojson"
out.write_text(json.dumps({"type": "FeatureCollection",
                           "obtenido": datetime.now(timezone.utc).date().isoformat(),
                           "fuente": SERVICE, "features": feats},
                          ensure_ascii=False, separators=(",", ":")))
print(f"{len(feats)} registros -> {out}")
