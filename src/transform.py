import pandas as pd
import numpy as np

def clean_data(df):
    """
    Limpieza universal de datos (Capa Bronce -> Plata)
    """
    print("--- Iniciando Limpieza de Datos ---")
    
    # 0. Reemplazar cadenas vacías o espacios con NaN
    df = df.replace(r'^\s*$', np.nan, regex=True)
    
    # 1. Eliminar duplicados exactos
    df = df.drop_duplicates()
    
    # 2. Limpieza de Texto (Nombres y Ciudades)
    columnas_texto = ['nombre', 'ciudad']
    for col in columnas_texto:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
            df[col] = df[col].replace(['Nan', 'None', '', 'Nan', 'Na'], np.nan)
            
    # Evitar nombres vacíos
    if 'nombre' in df.columns:
        df = df.dropna(subset=['nombre'])
        
    # Manejo Inteligente de IDs (Evitar colisiones y asignar a vacíos)
    if 'id_estudiante' in df.columns:
        # Convertir a string para poder manipular sufijos si es necesario
        df['id_estudiante'] = df['id_estudiante'].astype(str).str.replace(r'\.0$', '', regex=True)
        df['id_estudiante'] = df['id_estudiante'].replace(['nan', 'None', ''], np.nan)
        
        # Asignar un ID generado a los que no tienen ID
        mask_nulos = df['id_estudiante'].isna()
        if mask_nulos.any():
            generados = [f"GEN_{i}" for i in range(1, mask_nulos.sum() + 1)]
            df.loc[mask_nulos, 'id_estudiante'] = generados
            
        if 'nombre' in df.columns:
            # Eliminar duplicados del MISMO estudiante (Mismo ID y Nombre)
            df = df.drop_duplicates(subset=['id_estudiante', 'nombre'], keep='first')
            
            # Resolver colisión: Mismo ID pero DIFERENTE Nombre (Estudiantes distintos)
            # Agregamos un sufijo a los IDs duplicados iterativamente hasta que todos sean únicos
            while df.duplicated(subset=['id_estudiante']).any():
                duplicados_id = df.duplicated(subset=['id_estudiante'], keep='first')
                df.loc[duplicados_id, 'id_estudiante'] = df.loc[duplicados_id, 'id_estudiante'] + "_dup"
        else:
            # Si no hay columna de nombre, solo eliminamos los IDs duplicados por seguridad
            df = df.drop_duplicates(subset=['id_estudiante'], keep='first')
    
    # 3. Manejo de Fechas
    if 'fecha_ingreso' in df.columns:
        df['fecha_ingreso'] = pd.to_datetime(df['fecha_ingreso'], errors='coerce')
        # Fechas nulas se rellenan con la fecha actual para mantener integridad
        df['fecha_ingreso'] = df['fecha_ingreso'].fillna(pd.Timestamp.today())
    
    # 4. Manejo de Números (Promedio)
    if 'promedio' in df.columns:
        df['promedio'] = df['promedio'].astype(str).str.replace(',', '.')
        df['promedio'] = pd.to_numeric(df['promedio'], errors='coerce')
        df['promedio'] = df['promedio'].fillna(df['promedio'].mean())
    
    # 5. Reglas de Negocio (Edad)
    if 'edad' in df.columns:
        df['edad'] = pd.to_numeric(df['edad'], errors='coerce')
        df.loc[(df['edad'] < 0) | (df['edad'] > 90), 'edad'] = np.nan
        df['edad'] = df['edad'].fillna(df['edad'].median())
    
    print("✅ Limpieza completada.")
    return df

def create_star_schema(df):
    """
    Normalización: Transforma tabla plana a Modelo Estrella
    """
    print("--- Creando Modelo Estrella ---")
    
    # Dimensión Clientes (Estudiantes)
    dim_estudiantes = df[['id_estudiante', 'nombre', 'edad', 'ciudad']].drop_duplicates()
    
    # Dimensión Tiempo (Basada en la fecha de ingreso)
    dim_tiempo = pd.DataFrame({'fecha': df['fecha_ingreso'].unique()})
    dim_tiempo = dim_tiempo.dropna()
    dim_tiempo['año'] = dim_tiempo['fecha'].dt.year
    dim_tiempo['mes'] = dim_tiempo['fecha'].dt.month
    dim_tiempo['dia_semana'] = dim_tiempo['fecha'].dt.day_name()
    
    # Tabla de Hechos (Fact_Promedios)
    # Aquí solo dejamos IDs y las métricas numéricas
    fact_rendimiento = df[['id_estudiante', 'fecha_ingreso', 'promedio']]
    fact_rendimiento.columns = ['id_estudiante', 'fecha_id', 'promedio']
    
    return dim_estudiantes, dim_tiempo, fact_rendimiento