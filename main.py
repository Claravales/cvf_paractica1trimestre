import sqlite3
import pandas as pd
import streamlit as st
import altair as alt

# Configuración de la página (tiene que ir antes que cualquier otro st.*)
st.set_page_config(
    page_title="Consulta de ventas de nuestra tienda - Clara Vales",
    page_icon="🛒",
    layout="wide",
)

# Ruta al fichero SQLite
ruta_db = "test (1).db"

# Color principal de las gráficas de una sola serie (el mismo azul del tema)
COLOR_PRINCIPAL = "#1E4E8C"

# Colores para las gráficas con varias series (productos y categorías)
COLORES_SERIES = [
    "#1E4E8C", "#E07B39", "#2A9D8F", "#E9C46A", "#8E5EA2", "#5B8DB8",
    "#C8553D", "#6A994E", "#B07AA1", "#7F8C8D", "#3D5A80", "#D4A373",
    "#94A3B8",
]


@st.cache_data
def consultar(consulta: str) -> pd.DataFrame:
    """Ejecuta una consulta SQL sobre la base de datos y devuelve un DataFrame."""
    with sqlite3.connect(ruta_db) as conn:
        return pd.read_sql_query(consulta, conn)


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------

# Todas las ventas
CONSULTA_VENTAS = """
SELECT *
FROM sales_uuid su;
"""

# Cantidades de productos por día en los últimos 30 días con datos
CONSULTA_VENTAS_PRODUCTO = """
SELECT
    date(su.transaction_date) AS dia,
    pu.product_id,
    pu.product_name,
    SUM(su.quantity)          AS cantidad_total
FROM sales_uuid AS su
INNER JOIN products_uuid AS pu
    ON su.product_id = pu.product_id
WHERE date(su.transaction_date) > (
        SELECT date(MAX(transaction_date), '-30 days')
        FROM sales_uuid
    )
AND pu.product_name IS NOT NULL
GROUP BY
    date(su.transaction_date),
    pu.product_id,
    pu.product_name
ORDER BY
    dia DESC,
    pu.product_name;
"""

# Cantidades totales por categoría.
# Sin filtro de fecha: entra todo el histórico, incluidas las ventas con fecha nula.
# LEFT JOIN para no perder ventas cuyo producto no existe en products_uuid.
CONSULTA_VENTAS_CATEGORIA = """
SELECT
    COALESCE(pu.category, 'Sin categoría') AS categoria,
    SUM(su.quantity)                       AS cantidad_total
FROM sales_uuid su
LEFT JOIN products_uuid pu
    ON su.product_id = pu.product_id
GROUP BY COALESCE(pu.category, 'Sin categoría')
ORDER BY cantidad_total DESC;
"""

# Transacciones de enero de 2024 (consulta original del repo cvf_dashboard)
CONSULTA_ENERO_2024 = """
SELECT su.transaction_id
FROM sales_uuid su
WHERE su.transaction_date >= '2024-01-01'
  AND su.transaction_date < '2024-02-01';
"""

# Número de transacciones por día en enero de 2024 (para la gráfica de línea)
CONSULTA_ENERO_2024_DIA = """
SELECT
    date(su.transaction_date) AS dia,
    COUNT(*)                  AS transacciones
FROM sales_uuid su
WHERE su.transaction_date >= '2024-01-01'
  AND su.transaction_date < '2024-02-01'
GROUP BY date(su.transaction_date)
ORDER BY dia;
"""

# Número de pedidos con la fecha a null y con la fecha bien
CONSULTA_FECHAS = """
SELECT
    CASE
        WHEN su.transaction_date IS NULL THEN 'Sin fecha'
        ELSE 'Con fecha'
    END      AS estado,
    COUNT(*) AS pedidos
FROM sales_uuid su
GROUP BY estado
ORDER BY estado;
"""


def titulo_grafica(texto: str, subtitulo: str) -> alt.TitleParams:
    """Título de una gráfica, con un subtítulo que explica cómo está ordenada."""
    return alt.TitleParams(text=texto, subtitle=subtitulo, anchor="start",
                           fontSize=16, subtitleColor="#4B5563")


def mostrar_sql(*consultas: str) -> None:
    """Muestra, con su subtítulo, el código SQL de las consultas usadas en una sección."""
    st.markdown("#### 🧾 Consulta SQL")
    for consulta in consultas:
        st.code(consulta.strip(), language="sql")


# ---------------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------------

st.title("🛒 Consulta de ventas de nuestra tienda - Clara Vales")
st.caption("Resumen de las ventas registradas en la base de datos de la tienda.")

try:
    df_resultados = consultar(CONSULTA_VENTAS)
    df_totalVentasProducto = consultar(CONSULTA_VENTAS_PRODUCTO)
    df_totalVentasCategoria = consultar(CONSULTA_VENTAS_CATEGORIA)
    df_enero2024 = consultar(CONSULTA_ENERO_2024)
    df_enero2024_dia = consultar(CONSULTA_ENERO_2024_DIA)
    df_fechas = consultar(CONSULTA_FECHAS)
except Exception as e:
    st.error(f"Error al conectar o consultar la base de datos: {e}")
    st.stop()

fechas_nulas = int(df_resultados.transaction_date.isnull().sum())
fechas_no_nulas = int(df_resultados.transaction_date.notnull().sum())

# --- Indicadores principales -------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Transacciones", f"{len(df_resultados):,}".replace(",", "."), border=True)
col2.metric("Unidades vendidas", f"{int(df_resultados.quantity.sum()):,}".replace(",", "."), border=True)
col3.metric("Con fecha", fechas_no_nulas, border=True)
col4.metric("Sin fecha", fechas_nulas, border=True)

st.divider()

# --- Pestañas con cada consulta ---------------------------------------------
tab_fechas, tab_productos, tab_categorias, tab_enero, tab_datos = st.tabs([
    "📅 Calidad de las fechas",
    "📦 Ventas por producto",
    "🥧 Ventas por categoría",
    "📆 Enero 2024",
    "🗂️ Datos completos",
])

# 1. Pedidos con fecha nula frente a pedidos con fecha
with tab_fechas:
    st.subheader("Pedidos con y sin fecha")
    st.caption("Número de pedidos cuya fecha de transacción está vacía (null) "
               "frente a los que la tienen bien.")

    st.markdown("#### 📊 Gráfica")
    base = alt.Chart(df_fechas).encode(
        # Ordenadas de más a menos pedidos
        x=alt.X("estado:N", title="Estado de la fecha de la transacción", sort="-y",
                axis=alt.Axis(labelAngle=0)),
        y=alt.Y("pedidos:Q", title="Número de pedidos"),
    )
    barras_fechas = base.mark_bar(
        color=COLOR_PRINCIPAL, size=80,
        cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
    ).encode(
        tooltip=[
            alt.Tooltip("estado:N", title="Estado"),
            alt.Tooltip("pedidos:Q", title="Pedidos"),
        ],
    )
    etiquetas_fechas = base.mark_text(dy=-8, fontSize=14).encode(text="pedidos:Q")
    st.altair_chart(
        (barras_fechas + etiquetas_fechas).properties(
            title=titulo_grafica("Pedidos según si tienen fecha o no",
                                 "Ordenado de más a menos pedidos")),
        width="stretch",
    )

    mostrar_sql(CONSULTA_FECHAS)

# 2. Cantidades vendidas de cada producto por día en el último mes
with tab_productos:
    st.subheader("Cantidad vendida por producto y día (último mes)")
    if df_totalVentasProducto.empty:
        st.info("No hay ventas en el último mes de datos.")
    else:
        dia_inicio = df_totalVentasProducto["dia"].min()
        dia_fin = df_totalVentasProducto["dia"].max()
        st.caption(f"Ventas de los 30 días anteriores a la última fecha registrada "
                   f"(del {dia_inicio} al {dia_fin}).")

        # Resumen del periodo
        st.markdown("#### 📌 Resumen del periodo")
        m1, m2, m3 = st.columns(3)
        m1.metric("Días con ventas", df_totalVentasProducto["dia"].nunique(), border=True)
        m2.metric("Productos distintos", df_totalVentasProducto["product_name"].nunique(),
                  border=True)
        m3.metric("Unidades vendidas", int(df_totalVentasProducto["cantidad_total"].sum()),
                  border=True)

        # Solo se dibujan los días con ventas (eje por categorías, no por calendario),
        # así las barras no quedan perdidas en un eje de 30 días casi vacío.
        df_barras = df_totalVentasProducto.assign(
            dia_texto=pd.to_datetime(df_totalVentasProducto["dia"]).dt.strftime("%d/%m/%Y")
        )
        orden_dias = (df_barras.sort_values("dia")["dia_texto"].unique().tolist())

        st.markdown("#### 📊 Gráfica")
        base_barras = alt.Chart(df_barras).encode(
            x=alt.X("dia_texto:O", title="Día de la venta", sort=orden_dias,
                    axis=alt.Axis(labelAngle=0)),
        )
        barras = base_barras.mark_bar(
            size=56, cornerRadiusTopLeft=4, cornerRadiusTopRight=4,
            stroke="#EEF2F7", strokeWidth=2,
        ).encode(
            y=alt.Y("sum(cantidad_total):Q", title="Cantidad vendida (unidades)",
                    axis=alt.Axis(tickMinStep=1)),
            color=alt.Color("product_name:N", title="Producto",
                            scale=alt.Scale(range=COLORES_SERIES),
                            legend=alt.Legend(orient="bottom")),
            tooltip=[
                alt.Tooltip("dia_texto:O", title="Día"),
                alt.Tooltip("product_name:N", title="Producto"),
                alt.Tooltip("cantidad_total:Q", title="Cantidad vendida"),
            ],
        )
        # Total de unidades encima de cada barra
        totales = base_barras.mark_text(dy=-10, fontSize=14, fontWeight="bold",
                                        color="#1F2937").encode(
            y=alt.Y("sum(cantidad_total):Q"),
            text=alt.Text("sum(cantidad_total):Q"),
        )
        st.altair_chart(
            (barras + totales).properties(
                height=380,
                title=titulo_grafica("Unidades vendidas de cada producto por día",
                                     "Ordenado por fecha, del día más antiguo al más reciente")),
            width="stretch",
        )

    mostrar_sql(CONSULTA_VENTAS_PRODUCTO)

# 3. Categorías vendidas en todo el histórico
with tab_categorias:
    st.subheader("Productos vendidos por categoría (todo el histórico)")
    st.caption("Incluye todas las ventas, también las que tienen la fecha vacía.")

    st.markdown("#### 📊 Gráfica")
    col_grafica, col_tabla = st.columns([2, 1])
    with col_grafica:
        tarta = (
            alt.Chart(df_totalVentasCategoria)
            .mark_arc(innerRadius=60, stroke="#EEF2F7", strokeWidth=2)
            .encode(
                theta=alt.Theta("cantidad_total:Q", title="Cantidad vendida (unidades)"),
                color=alt.Color("categoria:N", title="Categoría de producto",
                                scale=alt.Scale(range=COLORES_SERIES),
                                sort=df_totalVentasCategoria["categoria"].tolist()),
                order=alt.Order("cantidad_total:Q", sort="descending"),
                tooltip=[
                    alt.Tooltip("categoria:N", title="Categoría"),
                    alt.Tooltip("cantidad_total:Q", title="Cantidad vendida"),
                ],
            )
        )
        st.altair_chart(
            tarta.properties(
                title=titulo_grafica("Unidades vendidas por categoría",
                                     "Ordenado de la categoría que más vende a la que menos")),
            width="stretch",
        )
    with col_tabla:
        st.dataframe(
            df_totalVentasCategoria.rename(columns={
                "categoria": "Categoría",
                "cantidad_total": "Cantidad vendida",
            }),
            hide_index=True,
            width="stretch",
        )

    mostrar_sql(CONSULTA_VENTAS_CATEGORIA)

# 4. Transacciones de enero de 2024
with tab_enero:
    st.subheader("Transacciones de enero de 2024")
    st.caption("Transacciones con fecha entre el 1 y el 31 de enero de 2024.")
    st.metric(label="Total de transacciones encontradas",
              value=len(df_enero2024), border=True)

    st.markdown("#### 📈 Gráfica")
    # Gráfica de línea con las transacciones de cada día del mes.
    # Los días sin ventas no salen en la consulta, así que se rellenan con 0
    # para que la línea baje a cero esos días en vez de saltárselos.
    dias_enero = pd.date_range("2024-01-01", "2024-01-31", freq="D")
    df_linea = (
        df_enero2024_dia
        .assign(dia=pd.to_datetime(df_enero2024_dia["dia"]))
        .set_index("dia")
        .reindex(dias_enero, fill_value=0)
        .rename_axis("dia")
        .reset_index()
    )
    linea = (
        alt.Chart(df_linea)
        .mark_line(color=COLOR_PRINCIPAL, strokeWidth=2,
                   point=alt.OverlayMarkDef(color=COLOR_PRINCIPAL, size=60))
        .encode(
            x=alt.X("dia:T", title="Día de enero de 2024", axis=alt.Axis(format="%d/%m")),
            y=alt.Y("transacciones:Q", title="Número de transacciones",
                    axis=alt.Axis(tickMinStep=1)),
            tooltip=[
                alt.Tooltip("dia:T", title="Día", format="%d/%m/%Y"),
                alt.Tooltip("transacciones:Q", title="Transacciones"),
            ],
        )
    )
    st.altair_chart(
        linea.properties(
            title=titulo_grafica("Transacciones por día en enero de 2024",
                                 "Ordenado por fecha, del 1 al 31 de enero")),
        width="stretch",
    )

    st.markdown("#### 📋 Transacciones encontradas")
    st.dataframe(df_enero2024, width="stretch")

    mostrar_sql(CONSULTA_ENERO_2024, CONSULTA_ENERO_2024_DIA)

# 5. Tabla con todas las ventas
with tab_datos:
    st.subheader("Todas las transacciones")
    st.dataframe(df_resultados, width="stretch")

    mostrar_sql(CONSULTA_VENTAS)
