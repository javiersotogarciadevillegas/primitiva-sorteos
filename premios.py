"""Baja el escrutinio (acertantes y premio de cada categoría) de los últimos sorteos de La Primitiva
y lo añade a premios.json, sin borrar nunca lo que ya había.

La web oficial (loteriasyapuestas.es) no deja bajar datos a programas (contesta 403), así que se usa
la página pública de resultados de TuLotero, que trae los 20 últimos sorteos con su escrutinio.
Como la tarea se ejecuta 3 veces por semana, el archivo va creciendo sorteo a sorteo.

Formato de premios.json:
  {"sorteos": {"aaaa-mm-dd": [[categoría, acertantes, premio en euros], ...]}}
"""
import datetime, json, pathlib, re, sys, urllib.request
from zoneinfo import ZoneInfo

AQUI = pathlib.Path(__file__).parent
ARCHIVO = AQUI / "premios.json"
URL = "https://tulotero.es/resultados-primitiva/"
MADRID = ZoneInfo("Europe/Madrid")

# Nombre de cada categoría, igual venga de donde venga
CATEGORIAS = [
    (r"^\s*esp", "Especial (6 + reintegro)"),
    (r"^\s*1", "1ª (6 aciertos)"),
    (r"^\s*2", "2ª (5 + complementario)"),
    (r"^\s*3", "3ª (5 aciertos)"),
    (r"^\s*4", "4ª (4 aciertos)"),
    (r"^\s*5", "5ª (3 aciertos)"),
    (r"^\s*reint", "Reintegro"),
]


def nombre_categoria(txt):
    for patron, nombre in CATEGORIAS:
        if re.search(patron, txt, re.I):
            return nombre
    return None


def numero_es(txt):
    """'100.986,89' -> 100986.89 ;  '89.993' -> 89993"""
    t = str(txt).replace("€", "").replace(" ", "").replace(".", "").replace(",", ".")
    try:
        x = float(t)
    except ValueError:
        return None
    return int(x) if x == int(x) else x


def leer_pagina(html):
    i = html.find('console.log({"resultados"')
    if i < 0:
        raise ValueError("no encuentro los resultados en la página (¿ha cambiado la web?)")
    datos, _ = json.JSONDecoder().raw_decode(html[i + len("console.log("):])
    res = {}
    for s in datos.get("resultados", []):
        try:
            fecha = datetime.datetime.fromtimestamp(s["fecha"] / 1000, MADRID).date().isoformat()
            filas = s["tablaEscrutinio"]["rows"]
        except (KeyError, TypeError):
            continue
        cats, vistos = [], set()
        for fila in filas:
            campos = [str(c.get("label", "")) for c in fila.get("fields", [])]
            if len(campos) < 3:
                continue
            nombre = nombre_categoria(campos[0])
            if nombre in vistos:  # empieza otra tabla (Joker): se acabó
                break
            if not nombre:
                continue
            vistos.add(nombre)
            cats.append([nombre, numero_es(campos[1]), numero_es(campos[2])])
            if nombre == "Reintegro":
                break
        if len(cats) >= 6:
            res[fecha] = cats
    return res


def main():
    todo = json.loads(ARCHIVO.read_text(encoding="utf-8")) if ARCHIVO.exists() and ARCHIVO.stat().st_size else {}
    sorteos = todo.get("sorteos", {})
    if len(sys.argv) > 1:  # para probar con una página guardada
        html = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        pet = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (primitiva-sorteos)"})
        with urllib.request.urlopen(pet, timeout=60) as r:
            html = r.read().decode("utf-8")
    nuevos = leer_pagina(html)
    if not nuevos:
        sys.exit("No he sacado ningún sorteo con premios de la página.")
    antes = len(sorteos)
    sorteos.update(nuevos)
    salida = {"sorteos": dict(sorted(sorteos.items()))}
    ARCHIVO.write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Leídos {len(nuevos)} sorteos ({min(nuevos)} a {max(nuevos)}). "
          f"premios.json: {len(salida['sorteos'])} sorteos ({len(salida['sorteos']) - antes} nuevos).")


if __name__ == "__main__":
    main()
