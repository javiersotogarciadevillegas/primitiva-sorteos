"""Baja el histórico de La Primitiva de la hoja pública de lotoideas.com y lo deja en sorteos.json.

Formato de sorteos.json: una lista ordenada por fecha de [fecha "aaaa-mm-dd", [6 números], complementario, reintegro|null].
Lo usan las páginas primitiva.html y mi-primitiva.html (botón «Actualizar desde internet»).
Uso: python3 actualizar.py            (con internet)
     python3 actualizar.py hoja.csv … (con archivos CSV ya bajados, para probar)
"""
import csv, datetime, io, json, pathlib, re, sys, urllib.request

AQUI = pathlib.Path(__file__).parent
BASE = ("https://docs.google.com/spreadsheets/d/e/2PACX-1vTov1BuA0nkVGTS48arpPFkc9cG7B40Xi3BfY6iqcWTrMwCBg5b50"
        "-WwvnvaR6mxvFHbDBtYFKg5IsJ/pub?gid={}&single=true&output=csv")
FECHA = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")

def sorteos_de_csv(texto):
    """De cada fila con fecha saca [fecha, [6 números], C, R]. Se salta las filas incompletas o raras."""
    res, raras = {}, 0
    for fila in csv.reader(io.StringIO(texto)):
        celdas = [c.strip() for c in fila]
        for i, c in enumerate(celdas):
            m = FECHA.match(c)
            if not m:
                continue
            try:
                d, mes, a = map(int, m.groups())
                iso = datetime.date(a, mes, d).isoformat()
                resto = celdas[i + 1:]
                n = sorted(int(x) for x in resto[:6])
                comp = int(resto[6])
                r = int(resto[7]) if len(resto) > 7 and resto[7] != "" else None
                assert len(set(n)) == 6 and all(1 <= x <= 49 for x in n)
                assert 1 <= comp <= 49 and comp not in n
                assert r is None or 0 <= r <= 9
                res[iso] = [iso, n, comp, r]
            except (ValueError, IndexError, AssertionError):
                raras += 1
            break
    return res, raras

def main():
    textos = []
    if len(sys.argv) > 1:
        textos = [pathlib.Path(f).read_text(encoding="utf-8") for f in sys.argv[1:]]
    else:
        for g in (0, 1):
            pet = urllib.request.Request(BASE.format(g), headers={"User-Agent": "primitiva-sorteos"})
            with urllib.request.urlopen(pet, timeout=60) as r:
                textos.append(r.read().decode("utf-8"))
    todos = {}
    for t in textos:
        res, raras = sorteos_de_csv(t)
        print(f"Hoja: {len(res)} sorteos" + (f" ({raras} filas raras sin usar)" if raras else ""))
        todos.update(res)
    if len(todos) < 4000:
        sys.exit(f"Solo hay {len(todos)} sorteos: algo ha ido mal, no toco sorteos.json.")
    lista = sorted(todos.values())
    # Nunca se pierden sorteos: si alguno de los que ya había no viene ahora, se conserva.
    viejo = AQUI / "sorteos.json"
    if viejo.exists():
        for s in json.loads(viejo.read_text(encoding="utf-8")):
            if s[0] not in todos:
                lista.append(s)
        lista.sort()
    viejo.write_text(json.dumps(lista, separators=(",", ":")), encoding="utf-8")
    print(f"sorteos.json: {len(lista)} sorteos, del {lista[0][0]} al {lista[-1][0]}")

if __name__ == "__main__":
    main()
