import sqlite3
import pandas as pd
import streamlit as st

# Título de la aplicación
st.title("Consulta de Transacciones - Enero 2024")

# 1. Ruta a tu fichero SQLite (cambia 'tu_base_de_datos.db' por el nombre real de tu archivo)
ruta_db = "test (1).db"

# 2. Tu consulta SQL
consulta = """
SELECT su.transaction_id 
FROM sales_uuid su 
WHERE su.transaction_date >= '2024-01-01' 
  AND su.transaction_date < '2024-02-01';
"""

try:
    # 3. Conectar a la base de datos y ejecutar la consulta
    with sqlite3.connect(ruta_db) as conn:
        df_resultados = pd.read_sql_query(consulta, conn)

    # 4. Mostrar resultados en Streamlit
    st.metric(label="Total de transacciones encontradas", value=len(df_resultados))
    st.dataframe(df_resultados, use_container_width=True)

except Exception as e:
    st.error(f"Error al conectar o consultar la base de datos: {e}")
