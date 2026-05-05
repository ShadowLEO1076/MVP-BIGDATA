import pandas as pd
import numpy as np

def clean_data(df):
    """
    Limpieza universal de datos (Capa Bronce -> Plata)
    """
    print("--- Iniciando Limpieza de Datos ---")
    
    # 1. Eliminar duplicados exactos
    df = df.drop_duplicates()
    
    # 2. Limpieza de Texto (Nombres y Ciudades)
    # Quitamos espacios y estandarizamos a título/minúscula
    columnas_texto = ['nombre', 'ciudad']
    for col in columnas_texto:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    
    # 3. Manejo de Fechas
    # 'errors=coerce' convierte lo que no entiende en NaT (nulo de fecha)
    df['fecha_ingreso'] = pd.to_datetime(df['fecha_ingreso'], errors='coerce')
    
    # 4. Manejo de Números (Promedio)
    # Reemplazamos coma por punto y convertimos a numérico
    if 'promedio' in df.columns:
        df['promedio'] = df['promedio'].astype(str).str.replace(',', '.')
        df['promedio'] = pd.to_numeric(df['promedio'], errors='coerce')
    
    # 5. Reglas de Negocio (Edad)
    # Si la edad es < 0 o > 90, la marcamos como nula para imputar después
    df.loc[(df['edad'] < 0) | (df['edad'] > 90), 'edad'] = np.nan
    # Imputamos la edad con la mediana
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