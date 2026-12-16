#!/usr/bin/env python3
"""Descarga la temperatura media diaria (ERA5 vía Open-Meteo) para varios municipios
de Puerto Rico, calcula medias anuales y anomalías respecto a 1961–1990,
y escribe data/rayas.json. Solo biblioteca estándar."""
import json, time, urllib.request, urllib.parse
from datetime import date
from pathlib import Path

LUGARES = {  # nombre: (lat, lon)
    "San Juan": (18.466, -66.106),  # Cataño y Dorado caen en la misma celda
    "Ponce": (18.011, -66.614),
    "Mayagüez": (18.201, -67.139),
    "Loíza": (18.431, -65.880),
    "Arecibo": (18.472, -66.716),
    "Vieques": (18.126, -65.440),
    "Adjuntas": (18.163, -66.722),  # montaña: contraste con la costa
}
INICIO, FIN = 1940, 2025
BASE = (1961, 1990)
URL = "https://archive-api.open-meteo.com/v1/archive?"

def anual(lat, lon):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon,
        "start_date": f"{INICIO}-01-01", "end_date": f"{FIN}-12-31",
        "daily": "temperature_2m_mean", "timezone": "America/Puerto_Rico",
        # Solo ERA5: el modelo por defecto (best_match) cambia a IFS en 2017
        # y produce un salto artificial de ~1 °C en las series.
        "models": "era5",
    })
    with urllib.request.urlopen(URL + q, timeout=120) as r:
        j = json.load(r)
    d = j["daily"]
    por_ano = {}
    for dia, t in zip(d["time"], d["temperature_2m_mean"]):
        if t is not None:
            por_ano.setdefault(int(dia[:4]), []).append(t)
    # solo años (casi) completos
    medias = {a: sum(v) / len(v) for a, v in por_ano.items() if len(v) >= 360}
    return medias, (j["latitude"], j["longitude"])

def lugar(nombre, medias, celda):
    ref = sum(medias[a] for a in range(BASE[0], BASE[1] + 1)) / (BASE[1] - BASE[0] + 1)
    return {"nombre": nombre, "celda_era5": celda, "media_base": round(ref, 2),
            "serie": [{"ano": a, "t": round(t, 2), "anom": round(t - ref, 3)}
                      for a, t in sorted(medias.items())]}

def main():
    salida = {"fuente": "Open-Meteo Historical Weather API (ERA5, ECMWF/Copernicus)",
              "variable": "temperature_2m_mean", "base": list(BASE),
              "obtenido": date.today().isoformat(), "lugares": []}
    todas, celdas = [], set()
    for i, (nombre, (lat, lon)) in enumerate(LUGARES.items()):
        if i:  # cada petición de 86 años "pesa" mucho: una por minuto
            time.sleep(65)
        print("descargando", nombre)
        medias, celda = anual(lat, lon)
        if celda in celdas:  # ~25 km: dos municipios pueden compartir celda
            print(f"  {nombre} repite la celda {celda}; se omite")
            continue
        celdas.add(celda)
        todas.append(medias)
        salida["lugares"].append(lugar(nombre, medias, list(celda)))
    anos = sorted(set.intersection(*(set(m) for m in todas)))
    isla = {a: sum(m[a] for m in todas) / len(todas) for a in anos}
    salida["lugares"].insert(0, lugar("Puerto Rico (promedio)", isla, None))
    Path(__file__).with_name("data").mkdir(exist_ok=True)
    Path(__file__).with_name("data").joinpath("rayas.json").write_text(
        json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

if __name__ == "__main__":
    main()
