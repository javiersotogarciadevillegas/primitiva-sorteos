# Resultados de La Primitiva

Todos los sorteos de La Primitiva desde el 17/10/1985, en un solo archivo: **`sorteos.json`**.

Cada sorteo es `["aaaa-mm-dd", [6 números ordenados], complementario, reintegro]` (el reintegro es `null` en los
sorteos antiguos que no lo tenían).

- **`premios.json`**: acertantes y premio de cada categoría de cada sorteo, sacados de la web oficial de
  Loterías y Apuestas del Estado (`premios.py`). El histórico se va completando poco a poco, de lo más nuevo a lo más viejo.
- Los números salen de la hoja pública de [lotoideas.com](https://www.lotoideas.com/primitiva-resultados-historicos-de-todos-los-sorteos/).
- Se actualizan solos los martes, viernes y domingos (`.github/workflows/actualizar.yml`).
- Este repositorio es público para que las páginas `primitiva.html` y `mi-primitiva.html` puedan leerlo con el
  botón «🌐 Actualizar desde internet» (el navegador deja leer los archivos de un repositorio público de GitHub).

Sin garantía: comprueba siempre tus boletos con los resultados oficiales.
