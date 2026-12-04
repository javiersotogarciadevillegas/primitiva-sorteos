"""Baja el escrutinio (acertantes y premio de cada categoría) de cada sorteo de La Primitiva
de la web oficial de Loterías y Apuestas del Estado y lo guarda en premios.json.

Formato de premios.json:
  {"sorteos": {"aaaa-mm-dd": [[categoría, acertantes, premio en euros], ...]},
   "meses": ["aaaa-mm", ...]}   <- meses ya bajados (para no repetirlos)
Cada vez baja los 2 últimos meses (por si hay sorteos nuevos) y, además, hasta MAX_MESES meses
antiguos que falten, del más nuevo al más viejo: así el histórico se completa poco a poco.
"""
import datetime, json, pathlib, sys, time, urllib.request

AQUI = pathlib.Path(__file__).parent
ARCHIVO = AQUI / "premios.json"
URL = ("https://www.loteriasyapuestas.es/servicios/buscadorSorteos?game_id=LAPR&celebrados=true"
       "&fechaInicioInclusiva={}&fechaFinInclusiva={}")
MAX_MESES = 120
PRIMER_MES = datetime.date(1985, 10, 1)

def num(x):
    try:
        return float(str(x).replace(",", ".")) if "." in str(x) or "," in str(x) else int(x)
    except (TypeError, ValueError):
        return None

def bajar_mes(primero):
    ultimo = (primero.replace(day=28) + datetime.timedelta(days=4)).replace(day=1) - datetime.timedelta(days=1)
    pet = urllib.request.Request(URL.format(primero.strftime("%Y%m%d"), ultimo.strftime("%Y%m%d")),
                                 headers={"User-Agent": "primitiva-sorteos (GitHub Actions)", "Accept": "application/json"})
    with urllib.request.urlopen(pet, timeout=60) as r:
        datos = json.loads(r.read().decode("utf-8"))
    res = {}
    for s in datos:
        fecha = str(s.get("fecha_sorteo", ""))[:10]
        cats = []
        for e in s.get("escrutinio") or []:
            nombre = str(e.get("tipo") or e.get("categoria") or "").strip()
            cats.append([nombre, num(e.get("ganadores")), num(e.get("premio"))])
        if len(fecha) == 10 and cats:
            res[fecha] = cats
    return res

def meses_hasta_hoy():
    m, hoy, lista = PRIMER_MES, datetime.date.today(), []
    while m <= hoy:
        lista.append(m)
        m = (m.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
    return lista

def main():
    todo = json.loads(ARCHIVO.read_text(encoding="utf-8")) if ARCHIVO.exists() else {"sorteos": {}, "meses": []}
    hechos = set(todo["meses"])
    meses = meses_hasta_hoy()
    recientes = meses[-2:]
    viejos = [m for m in reversed(meses[:-2]) if m.strftime("%Y-%m") not in hechos][:MAX_MESES]
    bien = mal = 0
    for m in recientes + viejos:
        try:
            nuevos = bajar_mes(m)
        except Exception as e:  # la web oficial a veces no contesta: se intenta la próxima vez
            mal += 1
            print(f"{m:%Y-%m}: no se ha podido ({e})")
            if mal >= 3 and bien == 0:
                break
            continue
        bien += 1
        todo["sorteos"].update(nuevos)
        if m not in recientes:
            hechos.add(m.strftime("%Y-%m"))
        print(f"{m:%Y-%m}: {len(nuevos)} sorteos con premios")
        time.sleep(1)
    todo["meses"] = sorted(hechos)
    todo["sorteos"] = dict(sorted(todo["sorteos"].items()))
    ARCHIVO.write_text(json.dumps(todo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"premios.json: {len(todo['sorteos'])} sorteos con premios. Meses bien: {bien}, mal: {mal}")
    if bien == 0:
        sys.exit("La web oficial no ha dejado bajar nada.")

if __name__ == "__main__":
    main()
