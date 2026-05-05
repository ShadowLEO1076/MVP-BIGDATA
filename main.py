import os
from src.extract import extract_data
from src.transform import clean_data, create_star_schema
from src.load import load_to_sql

def run_pipeline():
    # 1. Configuración de rutas dinámicas
    base_path = os.path.dirname(__file__)
    archivo_objetivo = os.path.join(base_path, "data", "raw", "estudiantes_sucios.csv")
    db_path = os.path.join(base_path, "data", "warehouse.db")
    
    print("==========================================")
    print("   INICIANDO PIPELINE DE DATOS NINJA      ")
    print("==========================================")

    # 2. Automatización: Reset del entorno (Idempotencia)
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("--- INFO: Warehouse previo eliminado para actualización limpia ---")
        except Exception as e:
            print(f"--- AVISO: No se pudo eliminar la DB previa: {e} ---")

    # 3. FASE 1: EXTRACCIÓN
    # Detecta formato y carga a DataFrame
    df_raw = extract_data(archivo_objetivo)
    
    if df_raw is not None:
        # 4. FASE 2: TRANSFORMACIÓN
        # Limpieza de nulos, duplicados, tipos y outliers
        df_clean = clean_data(df_raw)
        
        # Normalización a Modelo Estrella (Star Schema)
        dim_est, dim_tie, fact_ren = create_star_schema(df_clean)
        
        # 5. FASE 3: CARGA (LOAD)
        # Persistencia en SQL (SQLite)
        success = load_to_sql(dim_est, dim_tie, fact_ren, db_path)
        
        if success:
            print("\n==========================================")
            print(" ✅ PIPELINE FINALIZADO CON ÉXITO")
            print(f" 📂 Destino: {db_path}")
            print(" 📊 Estado: Datos listos para Power BI")
            print("==========================================")
        else:
            print("\n Error!!! en la fase de carga.")
    else:
        print("\n Error Crítico!!!!!!!!!: No se pudo extraer la fuente de datos.")

if __name__ == "__main__":
    run_pipeline()