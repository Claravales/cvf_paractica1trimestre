import sqlite3
import pandas as pd
import streamlit as st
import altair as alt

# Título de la aplicación
st.title("Consulta de Transacciones - Enero 2024")

# 1. Ruta a tu fichero SQLite (cambia 'tu_base_de_datos.db' por el nombre real de tu archivo)
ruta_db = "test (1).db"

# 2. Tu consulta SQL
consulta = """
SELECT * 
FROM sales_uuid su;
"""

try:
    # 3. Conectar a la base de datos y ejecutar la consulta
    with sqlite3.connect(ruta_db) as conn:
        df_resultados = pd.read_sql_query(consulta, conn)

    # 4. Mostrar resultados en Streamlit
    st.metric(label="Total de transacciones encontradas", value=len(df_resultados))
    st.dataframe(df_resultados, use_container_width=True)

    fechas_nulas = len(df_resultados[df_resultados.transaction_date.isnull()])
    # st.metric(label="Total de transacciones sin fecha", value=fechas_nulas)
    fechas_no_nulas = len(df_resultados[df_resultados.transaction_date.notnull()])
    # st.metric(label="Total de transacciones con fecha", value=fechas_no_nulas)

    df_fechas = pd.DataFrame([fechas_nulas, fechas_no_nulas],
                             columns=["numero_fechas"],
                             index=["Fechas nulas", "Fechas existentes"])
    st.bar_chart(data=df_fechas, color="violet")


    # Consulta para las cantidades de productos por dia en los ultimos 30 dias
    consulta = """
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
    with sqlite3.connect(ruta_db) as conn:
        df_totalVentasProducto = pd.read_sql_query(consulta, conn)

    # Gráfica de barras con las cantidades vendidas de cada producto por día
    st.subheader("Cantidad vendida por producto y día (último mes)")
    barras = (
        alt.Chart(df_totalVentasProducto)
        .mark_bar()
        .encode(
            x=alt.X("dia:T", title="Día"),
            y=alt.Y("sum(cantidad_total):Q", title="Cantidad vendida"),
            color=alt.Color("product_name:N", title="Producto"),
            tooltip=[
                alt.Tooltip("dia:T", title="Día"),
                alt.Tooltip("product_name:N", title="Producto"),
                alt.Tooltip("cantidad_total:Q", title="Cantidad vendida"),
            ],
        )
    )
    st.altair_chart(barras, use_container_width=True)

    # Consulta para las cantidades totales por categoria
    # Sin filtro de fecha: entra todo el histórico, incluidas las ventas con fecha nula.
    # LEFT JOIN para no perder ventas cuyo producto no existe en products_uuid.
    consulta = """
        SELECT
            COALESCE(pu.category, 'Sin categoría') AS categoria,
            SUM(su.quantity)                       AS cantidad_total
        FROM sales_uuid su
        LEFT JOIN products_uuid pu
            ON su.product_id = pu.product_id
        GROUP BY COALESCE(pu.category, 'Sin categoría')
        ORDER BY cantidad_total DESC;
    """
    with sqlite3.connect(ruta_db) as conn:
        df_totalVentasCategoria = pd.read_sql_query(consulta, conn)

    # Gráfica de tarta con las categorías vendidas
    st.subheader("Productos vendidos por categoría (todo el histórico)")
    tarta = (
        alt.Chart(df_totalVentasCategoria)
        .mark_arc()
        .encode(
            theta=alt.Theta("cantidad_total:Q", title="Cantidad vendida"),
            color=alt.Color("categoria:N", title="Categoría",
                            sort=df_totalVentasCategoria["categoria"].tolist()),
            order=alt.Order("cantidad_total:Q", sort="descending"),
            tooltip=[
                alt.Tooltip("categoria:N", title="Categoría"),
                alt.Tooltip("cantidad_total:Q", title="Cantidad vendida"),
            ],
        )
    )
    st.altair_chart(tarta, use_container_width=True)

except Exception as e:
    st.error(f"Error al conectar o consultar la base de datos: {e}")
