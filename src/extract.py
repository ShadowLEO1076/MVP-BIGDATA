import pandas as pd
import os

def extract_data(file_path):
    """
    Detecta la extensión del archivo y lo carga en un DataFrame de Pandas.
    """
    # 1. Extraer la extensión del archivo
    ext = os.path.splitext(file_path)[1].lower()
    
    print(f"--- Iniciando extracción: {os.path.basename(file_path)} ({ext}) ---")

    try:
        if ext == '.csv':
            # Separador flexible (coma o punto y coma)
            df = pd.read_csv(file_path, sep=None, engine='python', encoding='utf-8', on_bad_lines='skip')
            
        elif ext in ['.xlsx', '.xls']:
            # Lee la primera hoja por defecto
            df = pd.read_excel(file_path)
            
        elif ext == '.json':
            # Orientación automática para detectar registros
            df = pd.read_json(file_path)
            
        else:
            raise ValueError(f"Formato {ext} no soportado.")
        
        print(f"✅ Éxito: {len(df)} filas cargadas.")
        return df

    except Exception as e:
        print(f"❌ Error al extraer {file_path}: {e}")
        return None