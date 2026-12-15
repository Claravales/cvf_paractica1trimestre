# Consulta de ventas de nuestra tienda

Es un dashboard hecho con Streamlit que saca gráficas de las ventas de la tienda. Los datos están en la base de datos `test (1).db` (SQLite).

## Índice

- [Qué sale en la página](#qué-sale-en-la-página)
- [Cómo arrancarlo](#cómo-arrancarlo)
- [Con Docker](#con-docker)
- [Con Podman](#con-podman)
- [Archivos](#archivos)

## Qué sale en la página

Arriba salen unos números resumen y luego hay pestañas:

- **Calidad de las fechas:** cuántos pedidos tienen la fecha a null y cuántos la tienen bien.
- **Ventas por producto:** lo que se vendió de cada producto cada día del último mes que hay datos.
- **Ventas por categoría:** gráfica de tarta con las categorías vendidas desde siempre (también las que tienen la fecha a null).
- **Enero 2024:** las transacciones de enero de 2024, con una gráfica de línea por día.
- **Datos completos:** la tabla con todas las ventas.

## Cómo arrancarlo

Hay que hacerlo desde la terminal de Ubuntu (WSL), no desde PowerShell, porque `uv` está instalado ahí.

```bash
uv run streamlit run main.py
```

Y luego abres en el navegador lo que te sale, normalmente http://localhost:8501

## Con Docker

```bash
docker build -t dashboard .
docker run -p 8501:8501 dashboard
```

## Con Podman

Se usa el mismo `Dockerfile`, los comandos son casi iguales que con Docker:

```bash
podman build -t dashboard .
podman run --rm -p 8501:8501 dashboard
```

Luego abres http://localhost:8501 en el navegador. Para pararlo, `Ctrl+C` en la terminal (con `--rm` el contenedor se borra solo al pararlo).

Si quieres que se quede en segundo plano:

```bash
podman run -d --name dashboard -p 8501:8501 dashboard
podman stop dashboard   # para pararlo
podman rm dashboard     # para borrarlo
```

## Archivos

- `main.py`: el código de la página y las consultas SQL.
- `.streamlit/config.toml`: los colores de la página.
- `test (1).db`: la base de datos.
