import pandas as pd
import numpy as np

def generar_datos_sucios():
    data = {
        "id_estudiante": [1, 2, 2, 3, 4, 5], # El '2' está duplicado
        "nombre": [" Juan Perez", "Maria Garcia ", "luis rodriguez", "Ana Gomez", "  Carlos Ruiz", "Marta Lopez"],
        "fecha_ingreso": ["2023-01-15", "15/02/2023", "2023.03.10", "2023-04-05", None, "2023-06-20"],
        "edad": [20, -5, 22, 100, 19, np.nan], # Edades locas y un nulo
        "ciudad": ["Quito", "quito ", "GUAYAQUIL", "Cuenca", " quito", "Manta"],
        "promedio": ["8.5", "9,0", "7.5", "error", "9.2", "8.0"] # Formatos mixtos y un string
    }

    df = pd.DataFrame(data)
    
    # Asegúrate de que la carpeta existe
    import os
    if not os.path.exists('data/raw'):
        os.makedirs('data/raw')
    
    df.to_csv('data/raw/estudiantes_sucios.csv', index=False, encoding='utf-8')
    print("✅ Archivo 'estudiantes_sucios.csv' creado en data/raw/")

if __name__ == "__main__":
    generar_datos_sucios()