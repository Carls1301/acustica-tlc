#!/usr/bin/env python3
"""Regenera los datos de index.html desde el listado "Aportes Hnos Audio".

Uso: python3 -I scripts/actualizar.py PERSONAS.txt PAGOS.txt index.html [DD/MM/AAAA]

PERSONAS/PAGOS: un objeto JSON por linea con {"id":..., "data":{...}} (export de la db).
Solo publica nombre, compromiso y pagos: nunca rut ni nombre_banco.
"""
import sys, json, re, datetime

MESES = ["nov", "dic", "ene", "feb", "mar"]

def load(f):
    out = []
    for l in open(f, encoding="utf-8"):
        i = l.find("{")
        if i >= 0:
            out.append(json.loads(l[i:]))
    return out

def main():
    pf, gf, html = sys.argv[1:4]
    fecha = sys.argv[4] if len(sys.argv) > 4 else datetime.date.today().strftime("%d/%m/%Y")
    P = load(pf); G = load(gf)
    pagos = {}
    for g in G:
        d = g["data"]
        if d.get("mes") not in MESES:
            continue
        x = {}
        if d.get("tipo") == "NA" or d.get("na"):
            x = {"na": True}
        else:
            x = {"f": d.get("fecha") or "", "t": d.get("tipo") or "T", "v": int(d.get("monto") or 0)}
        pagos.setdefault(d["persona"], {})[d["mes"]] = x
    D = []
    for p in sorted(P, key=lambda p: p["data"].get("n", 0)):
        d = p["data"]
        m = pagos.get(p["id"], {})
        D.append({"n": d["n"], "nombre": d["nombre"], "c": int(d.get("monto") or 0),
                  "m": {k: m[k] for k in MESES if k in m}})
    s = open(html, encoding="utf-8").read()
    nueva = "const D=" + json.dumps(D, ensure_ascii=False) + ",M="
    s, n1 = re.subn(r"^const D=\[.*\],M=", lambda _: nueva, s, count=1, flags=re.M)
    s, n2 = re.subn(r"Datos al \d{2}/\d{2}/\d{4}\.", "Datos al " + fecha + ".", s, count=1)
    if n1 != 1 or n2 != 1:
        sys.exit("No encontre la linea de datos o la fecha en index.html")
    open(html, "w", encoding="utf-8").write(s)
    print(f"{len(D)} personas, {sum(len(r['m']) for r in D)} pagos, datos al {fecha}")

main()
