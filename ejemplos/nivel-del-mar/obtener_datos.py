#!/usr/bin/env python3
"""Descarga el nivel medio mensual del mar del mareógrafo de San Juan, La Puntilla
(NOAA CO-OPS 9755371) y la tendencia oficial, calcula tendencias lineales por
periodo y escribe data/nivel.json. Solo biblioteca estándar."""
import json, time, urllib.request
from datetime import date
from pathlib import Path

EST = "9755371"
API = "https://api.tidesandcurrents.noaa.gov"
DATOS = (f"{API}/api/prod/datagetter?product=monthly_mean&station={EST}&datum=MSL"
         "&units=metric&time_zone=gmt&format=json&application=DHHub"
         "&begin_date={a}0101&end_date={b}1231")
TENDENCIA = f"{API}/dpapi/prod/webapi/product/sealvltrends.json?station={EST}"
INICIO, FIN = 1962, 2025

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)

def ajuste(pts):
    """Mínimos cuadrados: pendiente (m/año) e intercepto para [(x, y)]."""
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    return b, my - b * mx

def main():
    meses = []
    for a in range(INICIO, FIN + 1, 10):  # bloques de 10 años, uno por segundo
        d = get(DATOS.format(a=a, b=min(a + 9, FIN)))
        meses += [{"ano": int(r["year"]), "mes": int(r["month"]),
                   "msl": float(r["MSL"])} for r in d["data"] if r["MSL"] != ""]
        time.sleep(1)
    oficial = next(s for s in get(TENDENCIA)["SeaLvlTrends"] if s["stationId"] == EST)
    pts = [(m["ano"] + (m["mes"] - 0.5) / 12, m["msl"]) for m in meses]
    tend = {}
    for clave, (a, b) in {"total": (INICIO, FIN), "p1": (INICIO, 1992), "p2": (1993, FIN)}.items():
        sel = [p for p in pts if a <= p[0] < b + 1]
        m, c = ajuste(sel)
        tend[clave] = {"desde": a, "hasta": b, "mm_ano": round(m * 1000, 2),
                       "pendiente": m, "intercepto": c, "n": len(sel)}
    salida = {
        "estacion": EST, "nombre": "San Juan, La Puntilla, Bahía de San Juan",
        "datum": "MSL (época 1983–2001), metros", "obtenido": date.today().isoformat(),
        "tendencia_oficial": {  # NOAA la publica en pulgadas/década
            "mm_ano": round(oficial["trend"] * 2.54, 2),
            "error_mm_ano": round(oficial["trendError"] * 2.54, 2),
            "desde": oficial["startDate"], "hasta": oficial["endDate"]},
        "tendencias": tend, "meses": meses,
    }
    out = Path(__file__).with_name("data"); out.mkdir(exist_ok=True)
    (out / "nivel.json").write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")),
                                    encoding="utf-8")

if __name__ == "__main__":
    # comprobación mínima del ajuste: y = 2x + 1
    b, c = ajuste([(0, 1), (1, 3), (2, 5)]); assert abs(b - 2) < 1e-9 and abs(c - 1) < 1e-9
    main()
