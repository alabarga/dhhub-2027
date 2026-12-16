#!/usr/bin/env python3
"""Descarga el calendario de floración de árboles de Puerto Rico desde iNaturalist.

Uso: python3 obtener_datos.py
(si Python no encuentra certificados en macOS: SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py)
   (solo biblioteca estándar; ~1 s entre peticiones)
Salida: data/floracion.json
"""
import json, time, urllib.parse, urllib.request, datetime, pathlib

API = "https://api.inaturalist.org/v1/"
PLACE = 6848          # Puerto Rico (territorio), vía /places/autocomplete?q=Puerto%20Rico
FLOWERING = {"term_id": 12, "term_value_id": 13}   # Plant Phenology = Flowering
MIN_OBS = 25          # especies con menos observaciones en flor se descartan

CANDIDATAS = [  # (nombre común, nombre científico)
    ("Flamboyán", "Delonix regia"),
    ("Roble blanco", "Tabebuia heterophylla"),
    ("Maga", "Thespesia grandiflora"),
    ("Capá prieto", "Cordia alliodora"),
    ("Emajagua", "Hibiscus tiliaceus"),   # iNaturalist no usa Talipariti tiliaceum
    ("Tulipán africano", "Spathodea campanulata"),
    ("Mangle rojo", "Rhizophora mangle"),
    ("Ceiba", "Ceiba pentandra"),
    ("Uva playera", "Coccoloba uvifera"),
    ("Emajagüilla", "Thespesia populnea"),
    ("Alelí", "Plumeria alba"),
    ("Guayacán", "Guaiacum officinale"),
]


def get(path, **params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "DHHub-UPR-ejemplos/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    time.sleep(1)  # etiqueta de la API: peticiones secuenciales y pausadas
    return data


def semanas(params):
    h = get("observations/histogram", place_id=PLACE, interval="week_of_year",
            verifiable="true", **params)["results"]["week_of_year"]
    return [h.get(str(w), 0) for w in range(1, 54)]


def main():
    especies, descartadas = [], []
    for comun, cientifico in CANDIDATAS:
        taxa = get("taxa/autocomplete", q=cientifico, rank="species")["results"]
        taxon = next((t for t in taxa if t["name"] == cientifico), None)
        if not taxon:
            print("sin taxón:", cientifico); continue
        sem = semanas({"taxon_id": taxon["id"], **FLOWERING})
        total = get("observations", taxon_id=taxon["id"], place_id=PLACE,
                    verifiable="true", per_page=0)["total_results"]
        print(f"{cientifico}: {sum(sem)} en flor / {total} obs.")
        if sum(sem) < MIN_OBS:
            descartadas.append({"comun": comun, "cientifico": cientifico, "obs_flor": sum(sem)})
            continue
        especies.append({"comun": comun, "cientifico": cientifico, "taxon_id": taxon["id"],
                         "obs_total": total, "obs_flor": sum(sem), "semanas": sem})
    # Esfuerzo de muestreo: todas las plantas en flor en PR, para comparar la estacionalidad
    esfuerzo = semanas({"taxon_id": 47126, **FLOWERING})
    out = {"fuente": "iNaturalist API v1", "place_id": PLACE,
           "obtenido": datetime.date.today().isoformat(),
           "esfuerzo_plantas_en_flor": esfuerzo, "min_obs": MIN_OBS, "especies": especies, "descartadas": descartadas}
    p = pathlib.Path(__file__).with_name("data") / "floracion.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("escrito", p)


if __name__ == "__main__":
    main()
