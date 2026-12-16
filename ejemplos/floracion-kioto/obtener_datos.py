#!/usr/bin/env python3
"""Descarga la serie de floración plena del cerezo en Kioto (812–hoy) desde Our World in Data.

Uso: python3 obtener_datos.py
(si Python no encuentra certificados en macOS: SSL_CERT_FILE=/etc/ssl/cert.pem python3 obtener_datos.py)
Salida: data/kioto.csv  (anio, dia_del_anio, promedio_30)
"""
import csv, io, pathlib, urllib.request

URL = ("https://ourworldindata.org/grapher/date-of-the-peak-cherry-tree-blossom-in-kyoto.csv"
       "?v=1&csvType=full&useColumnShortNames=true")

req = urllib.request.Request(URL, headers={"User-Agent": "DHHub-UPR-ejemplos/1.0"})
with urllib.request.urlopen(req, timeout=60) as r:
    filas = list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))

out = pathlib.Path(__file__).with_name("data") / "kioto.csv"
out.parent.mkdir(exist_ok=True)
with out.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["anio", "dia_del_anio", "promedio_30"])
    for fila in filas:
        dia, prom = fila["full_flowering_date"].strip(), fila["average_last_30_years"].strip()
        if dia or prom:
            w.writerow([fila["year"], dia, f"{float(prom):.2f}" if prom else ""])
print("escrito", out, len(filas), "filas")
