# Resultados de La Primitiva

Todos los sorteos de La Primitiva desde el 17/10/1985, en un solo archivo: **`sorteos.json`**.

Cada sorteo es `["aaaa-mm-dd", [6 números ordenados], complementario, reintegro]` (el reintegro es `null` en los
sorteos antiguos que no lo tenían).

- **`premios.json`**: acertantes y premio de cada categoría de cada sorteo, sacados de la página pública
  de resultados de TuLotero (`premios.py`), porque la web oficial no deja bajar datos a programas. Esa página trae los
  20 últimos sorteos; como la tarea se ejecuta 3 veces por semana, el archivo va creciendo y nunca se borra nada.
- Los números salen de la hoja pública de [lotoideas.com](https://www.lotoideas.com/primitiva-resultados-historicos-de-todos-los-sorteos/).
- Se actualizan solos los martes, viernes y domingos (`.github/workflows/actualizar.yml`).
- Este repositorio es público para que las páginas `primitiva.html` y `mi-primitiva.html` puedan leerlo con el
  botón «🌐 Actualizar desde internet» (el navegador deja leer los archivos de un repositorio público de GitHub).

Sin garantía: comprueba siempre tus boletos con los resultados oficiales.
