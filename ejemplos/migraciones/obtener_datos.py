#!/usr/bin/env python3
"""Descarga ocurrencias de GBIF para cinco aves migratorias y las agrega en
celdas de 1° por mes. Solo usa la biblioteca estándar de Python.

    python3 obtener_datos.py        # escribe data/migraciones.json

Muestreo: para cada especie, mes y año (2019-2024) se piden dos páginas de 300
registros (offset 0 y un offset aleatorio fijo por semilla), así la muestra se
reparte entre años y no depende del orden interno de GBIF. Además se piden los
conteos exactos (limit=0) del área del mapa y de los países del Caribe insular
para la gráfica de "pulso" (2015-2024).
"""
import json
import random
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

API = "https://api.gbif.org/v1"
SPECIES = [  # nombre científico, nombre común en Puerto Rico, nombre en inglés
    ("Setophaga ruticilla", "Candelita", "American Redstart"),
    ("Mniotilta varia", "Reinita trepadora", "Black-and-white Warbler"),
    ("Setophaga americana", "Reinita pechidorada", "Northern Parula"),
    ("Setophaga striata", "Reinita rayada", "Blackpoll Warbler"),
    ("Actitis macularius", "Playero coleador", "Spotted Sandpiper"),
]
YEARS = range(2019, 2025)          # años de la muestra espacial
COUNT_YEARS = "2015,2024"          # rango para los conteos exactos
BBOX = {"decimalLatitude": "-15,60", "decimalLongitude": "-130,-50"}
CARIBE = ["PR", "DO", "HT", "CU", "JM", "BS", "TC", "KY", "VI", "VG", "AI", "MF",
          "SX", "BL", "AG", "KN", "MS", "GP", "DM", "MQ", "LC", "VC", "GD", "BB",
          "TT", "AW", "CW", "BQ"]
PAGE = 300
OUT = Path(__file__).parent / "data" / "migraciones.json"


def get(path, params, tries=4):
    url = f"{API}/{path}?{urllib.parse.urlencode(params, doseq=True)}"
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                data = json.load(r)
            time.sleep(0.2)  # ser amables con la API
            return data
        except Exception as e:  # red inestable o 5xx: reintentar con espera
            print(f"  reintento {i + 1}: {e}")
            time.sleep(3 * (i + 1))
    raise RuntimeError(url)


def base(key, month):
    return {"taxonKey": key, "month": month, "hasCoordinate": "true",
            "hasGeospatialIssue": "false", "occurrenceStatus": "PRESENT"}


def main():
    rnd = random.Random(2027)
    licenses, datasets, out = Counter(), set(), []
    for sci, es, en in SPECIES:
        m = get("species/match", {"name": sci, "rank": "SPECIES"})
        key = m["usageKey"]
        print(sci, key)
        months, n_used, total, caribe = [], [], [], []
        for month in range(1, 13):
            q = {**base(key, month), **BBOX}
            cells = Counter()
            for year in YEARS:
                page = get("occurrence/search", {**q, "year": year, "limit": PAGE})
                recs = page["results"]
                c = min(page["count"], 10000)  # offsets grandes son muy lentos
                if c > 2 * PAGE:
                    off = rnd.randrange(PAGE, c - PAGE)
                    recs += get("occurrence/search",
                                {**q, "year": year, "limit": PAGE, "offset": off})["results"]
                for r in recs:
                    lat, lon = r.get("decimalLatitude"), r.get("decimalLongitude")
                    if lat is None or lon is None:
                        continue
                    cells[(int(lon // 1), int(lat // 1))] += 1
                    licenses[r.get("license", "?")] += 1
                    datasets.add(r.get("datasetKey"))
            months.append([[x + 0.5, y + 0.5, n] for (x, y), n in sorted(cells.items())])
            n_used.append(sum(cells.values()))
            cq = {**base(key, month), "year": COUNT_YEARS, "limit": 0}
            total.append(get("occurrence/search", {**cq, **BBOX})["count"])
            caribe.append(get("occurrence/search", {**cq, "country": CARIBE})["count"])
            print(f"  mes {month:2d}: {n_used[-1]} registros, {len(cells)} celdas, "
                  f"Caribe {caribe[-1]}/{total[-1]}")
        out.append({"key": key, "sci": sci, "es": es, "en": en, "months": months,
                    "used": n_used, "total": total, "caribe": caribe})
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "fuente": "GBIF.org, API de búsqueda de ocurrencias",
        "fecha": date.today().isoformat(),
        "anios_muestra": f"{YEARS[0]}-{YEARS[-1]}", "anios_conteo": COUNT_YEARS.replace(",", "-"),
        "celda_grados": 1, "licencias": dict(licenses), "n_datasets": len(datasets),
        "especies": out}, ensure_ascii=False, separators=(",", ":")))
    print("escrito", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
