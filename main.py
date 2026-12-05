import sqlite3
import pandas as pd
import streamlit as st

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

    # Consulta para las cantidades totales por categoria
    consulta ="""
        select pu.category , sum(su.quantity)
        from sales_uuid su
        left join products_uuid pu 
            on su.product_id=pu.product_id
        group by pu.category 
        --having product_name is not null
        order by category ;
    """
    with sqlite3.connect(ruta_db) as conn:
            df_totalVentasCategoria = pd.read_sql_query(consulta, conn)



    

except Exception as e:
    st.error(f"Error al conectar o consultar la base de datos: {e}")
