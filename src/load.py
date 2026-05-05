import sqlite3
import os

def load_to_sql(dim_estudiantes, dim_tiempo, fact_rendimiento):
    """
    Carga los DataFrames en una base de datos SQLite (Data Warehouse)
    """
    db_path = "data/warehouse.db"
    
    print(f"--- Iniciando Carga en el Warehouse: {db_path} ---")
    
    try:
        # Creamos la conexión
        conn = sqlite3.connect(db_path)
        
        # 1. Cargar Dimensión Estudiantes
        dim_estudiantes.to_sql('dim_estudiantes', conn, if_exists='replace', index=False)
        
        # 2. Cargar Dimensión Tiempo
        dim_tiempo.to_sql('dim_tiempo', conn, if_exists='replace', index=False)
        
        # 3. Cargar Tabla de Hechos
        fact_rendimiento.to_sql('fact_rendimiento', conn, if_exists='replace', index=False)
        
        conn.close()
        print("✅ Carga exitosa: Todas las tablas están en el Warehouse.")
        return True
        
    except Exception as e:
        print(f"❌ Error en la carga: {e}")
        return False