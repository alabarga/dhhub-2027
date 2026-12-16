#!/usr/bin/env python3
"""Fotografías FSA/OWI (Biblioteca del Congreso, dominio público) de Puerto Rico, 1937–1942,
geolocalizadas a mano a nivel de lugar/barrio/municipio.

Metadatos: base de datos de Photogrammar (Yale, derivada del catálogo de la Biblioteca del Congreso),
consultada por su API SQL pública. Imágenes: tile.loc.gov (JPG de 1024 px).
(El API JSON de loc.gov estaba bloqueado por Cloudflare al preparar este ejemplo.)

Solo biblioteca estándar. Uso: python3 obtener_datos.py  -> data/fotos.json + data/img/*.jpg
(si Python no encuentra certificados en macOS: SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py)
"""
import json, time, urllib.error, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

SQL = "https://digitalscholarshiplab.cartodb.com/api/v2/sql?format=JSON&q="
IMG = "https://tile.loc.gov/storage-services/service/pnp/"
HERE = Path(__file__).parent

# id LoC, título en español, lugar, lat, lon, precisión de la ubicación (asignada a mano)
FOTOS = [
    ("fsa1998023145", "Vista de parte del barrio obrero de La Perla desde las antiguas murallas españolas", "La Perla, Viejo San Juan", 18.4682, -66.1160, "barrio"),
    ("fsa1998023282", "El Morro, el histórico fuerte español, visto desde el mar", "El Morro, Viejo San Juan", 18.4712, -66.1240, "lugar (vista desde el mar: punto aproximado)"),
    ("fsa1998023154", "Casuchas construidas sobre el manglar de marea en el barrio obrero de Puerta de Tierra", "Puerta de Tierra, borde del caño San Antonio", 18.4598, -66.0935, "barrio, aprox."),
    ("fsa1998023256", "Niños en Puerta de Tierra; bajo las casas y la «acera», el agua del manglar de marea", "Puerta de Tierra, San Juan", 18.4605, -66.0985, "barrio, aprox."),
    ("fsa2000029334", "Una sección del enorme arrabal conocido como «El Fanguito»", "El Fanguito, caño Martín Peña (Santurce)", 18.4402, -66.0560, "barrio, aprox."),
    ("fsa2000029339", "Niños de El Fanguito; los «puentes» improvisados son la única forma de cruzar el fango", "El Fanguito, caño Martín Peña (Santurce)", 18.4392, -66.0625, "barrio, aprox."),
    ("fsa2000029247", "Bahía de Guánica; al fondo, Ensenada y la central de la South Puerto Rico Sugar Company", "Bahía de Guánica", 17.9655, -66.9255, "lugar (bahía), aprox."),
    ("fsa2000029495", "Paisaje mirando al sur hacia el pueblo de Guánica; al fondo, la costa suroeste", "Guánica", 17.9850, -66.9050, "municipio, aprox."),
    ("fsa2000029622", "A lo largo de la costa norte cerca de Camuy", "Costa de Camuy", 18.4885, -66.8480, "tramo costero, aprox."),
    ("fsa2000029638", "Caserío a lo largo de la costa entre Arecibo y Camuy", "Costa entre Arecibo y Camuy", 18.4905, -66.7700, "tramo costero, muy aprox."),
    ("fsa2000029570", "Casa de techo de paja de un trabajador agrícola, típica de la costa norte", "Arecibo (cercanías)", 18.4650, -66.6900, "municipio, aprox."),
    ("fsa2000029789", "Plantación de piña", "Arecibo (cercanías)", 18.4500, -66.6500, "municipio, aprox."),
    ("fsa2000029904", "Tierras de caña de azúcar a orillas del mar", "Costa de Manatí", 18.4780, -66.5000, "tramo costero, aprox."),
    ("fsa2000029491", "Parte de la pequeña y muy pobre aldea de pescadores en la costa suroeste", "Puerto Real, Cabo Rojo", 18.0755, -67.1875, "barrio"),
    ("fsa1998009760", "Lavando ropa en el río cerca del arrabal conocido como «El Machuelito»", "Machuelo, Ponce", 18.0300, -66.6100, "barrio, aprox."),
    ("fsa1998023117", "Vista aérea de cañaverales con tren de caña", "Ponce (cercanías)", 18.0050, -66.5650, "municipio, muy aprox."),
    ("fsa2000030256", "Valle de Yabucoa: estas tierras de caña son propiedad de la central de Yabucoa", "Valle de Yabucoa", 18.0450, -65.8850, "valle, aprox."),
    ("fsa1998023164", "Casa «a prueba de huracanes» y campo de tabaco en el proyecto La Plata", "La Plata, Aibonito", 18.1520, -66.2380, "barrio, aprox."),
    ("fsa2000029610", "Refugio contra huracanes junto a la casa de un trabajador agrícola", "Utuado (cercanías)", 18.2650, -66.7000, "municipio, aprox."),
    ("fsa2000029654", "Niños jugando en un río contaminado", "San Sebastián (cercanías)", 18.3370, -66.9900, "municipio, aprox."),
]


def fetch(url, intentos=4):
    req = urllib.request.Request(url, headers={"User-Agent": "DHHub-ejemplos/1.0"})
    for i in range(intentos):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.URLError as e:  # red, 429 o 5xx transitorios: esperar y reintentar
            if i == intentos - 1 or getattr(e, "code", 500) < 429:
                raise
            time.sleep(5 * 2 ** i)


def main():
    ids = ",".join(f"'{f[0]}/PP'" for f in FOTOS)
    q = ("select loc_item_link, call_number, img_large_path, photographer_name, year, month, caption "
         f"from photogrammar_photos where loc_item_link in ({ids})")
    rows = {r["loc_item_link"].split("/")[0]: r
            for r in json.loads(fetch(SQL + urllib.parse.quote(q)))["rows"]}

    (HERE / "data" / "img").mkdir(parents=True, exist_ok=True)
    out = []
    for lid, titulo, lugar, lat, lon, prec in FOTOS:
        r = rows[lid]
        img = HERE / "data" / "img" / f"{lid}.jpg"
        if not img.exists():
            img.write_bytes(fetch(IMG + r["img_large_path"]))
            time.sleep(1.5)
        out.append({
            "id": lid, "titulo": titulo, "titulo_original": r["caption"],
            "fotografo": r["photographer_name"], "anio": int(r["year"]),
            "mes": int(r["month"]) if r["month"] else None,
            "lugar": lugar, "lat": lat, "lon": lon, "precision": prec,
            "signatura": r["call_number"], "img": f"data/img/{lid}.jpg",
            "loc": f"https://www.loc.gov/item/{lid}/",
        })
        print(lid, r["year"], r["photographer_name"], lugar, flush=True)

    (HERE / "data" / "fotos.json").write_text(json.dumps(
        {"obtenido": date.today().isoformat(), "fotos": out}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
