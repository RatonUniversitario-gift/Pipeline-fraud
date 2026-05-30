"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Etapa 2: Limpieza y Transformación del Dataset
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
Transformaciones aplicadas:
    L1 - Eliminación columna 'Unnamed: 0' (índice duplicado)
    L2 - Eliminación de duplicados
    L3 - Estandarización de texto (strip + lowercase)
    L4 - Winsorización de 'amt' al percentil 99
    T1 - Conversión 'trans_date_trans_time' a datetime
    T2 - Conversión 'dob' a datetime y creación de columna 'age'
    T3 - Creación de columna 'age_group' (rangos etarios)
    T4 - Extracción de 'trans_hour' y 'trans_dayofweek' desde datetime
    T5 - Mapeo de 'gender' M/F a 1/0
    T6 - Enmascaramiento de 'cc_num' (PII)
=============================================================================
"""

import os
import logging
import pandas as pd
import numpy as np
from datetime import datetime

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "02_limpieza.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
INPUT_PATH = os.path.join(BASE_DIR, "..", "data", "raw", "02_fraudTest.csv")
OUT_DIR    = os.path.join(BASE_DIR, "..", "data", "clean")
os.makedirs(OUT_DIR, exist_ok=True)


# ── Limpieza ──────────────────────────────────────────────────────────────────

def cargar_raw(ruta: str) -> pd.DataFrame:
    """Carga el CSV original y retorna una copia defensiva."""
    log.info("=" * 60)
    log.info("INICIO ETAPA 2 - LIMPIEZA Y TRANSFORMACIÓN")
    log.info("=" * 60)
    df = pd.read_csv(ruta)
    log.info(f"Dataset cargado: {df.shape[0]:,} filas x {df.shape[1]} columnas")
    return df.copy()


def eliminar_columna_indice(df: pd.DataFrame) -> pd.DataFrame:
    """L1 - Elimina 'Unnamed: 0' que es un índice duplicado innecesario."""
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])
        log.info("[L1] Columna 'Unnamed: 0' eliminada")
    else:
        log.info("[L1] 'Unnamed: 0' no encontrada, se omite")
    return df


def eliminar_duplicados(df: pd.DataFrame) -> pd.DataFrame:
    """L2 - Elimina filas duplicadas exactas."""
    antes = len(df)
    df = df.drop_duplicates()
    eliminados = antes - len(df)
    log.info(f"[L2] Duplicados eliminados: {eliminados}")
    return df


def estandarizar_texto(df: pd.DataFrame) -> pd.DataFrame:
    """L3 - Strip y lowercase en columnas string."""
    cols = df.select_dtypes(include="object").columns.tolist()
    for col in cols:
        df[col] = df[col].str.strip().str.lower()
    log.info(f"[L3] Texto estandarizado en: {cols}")
    return df


def winsorizacion_amt(df: pd.DataFrame) -> pd.DataFrame:
    """L4 - Winsorización de 'amt' al percentil 99 para reducir outliers."""
    p99 = df["amt"].quantile(0.99)
    outliers = (df["amt"] > p99).sum()
    df["amt"] = df["amt"].clip(upper=p99)
    log.info(f"[L4] 'amt' winsorizado al P99=${p99:.2f} → {outliers:,} registros ajustados")
    return df


# ── Transformación ────────────────────────────────────────────────────────────

def convertir_fechas(df: pd.DataFrame) -> pd.DataFrame:
    """T1 - Convierte 'trans_date_trans_time' de string a datetime."""
    df["trans_date_trans_time"] = pd.to_datetime(df["trans_date_trans_time"])
    log.info("[T1] 'trans_date_trans_time' convertido a datetime")
    return df


def calcular_edad(df: pd.DataFrame) -> pd.DataFrame:
    """T2 - Convierte 'dob' y calcula edad del titular en años."""
    df["dob"] = pd.to_datetime(df["dob"])
    fecha_ref = df["trans_date_trans_time"].max()
    df["age"] = ((fecha_ref - df["dob"]).dt.days / 365.25).astype(int)
    log.info(f"[T2] Edad calculada — Min: {df['age'].min()} | Max: {df['age'].max()} | Media: {df['age'].mean():.1f}")
    return df


def crear_age_group(df: pd.DataFrame) -> pd.DataFrame:
    """T3 - Crea columna 'age_group' con rangos etarios."""
    bins   = [0, 25, 35, 45, 55, 65, 120]
    labels = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
    df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels, right=True)
    dist = df["age_group"].value_counts().sort_index()
    log.info(f"[T3] 'age_group' creado:\n{dist.to_string()}")
    return df


def extraer_features_tiempo(df: pd.DataFrame) -> pd.DataFrame:
    """T4 - Extrae hora y día de semana desde la fecha de transacción."""
    df["trans_hour"]      = df["trans_date_trans_time"].dt.hour
    df["trans_dayofweek"] = df["trans_date_trans_time"].dt.dayofweek  # 0=lunes, 6=domingo
    log.info("[T4] Columnas 'trans_hour' y 'trans_dayofweek' creadas")
    return df


def mapear_gender(df: pd.DataFrame) -> pd.DataFrame:
    """T5 - Mapea 'gender' de m/f a 1/0."""
    df["gender"] = df["gender"].map({"m": 1, "f": 0})
    nulos = df["gender"].isnull().sum()
    if nulos > 0:
        log.warning(f"[T5] {nulos} valores de 'gender' no mapeados → NaN")
    else:
        log.info("[T5] 'gender' mapeado: m→1 / f→0")
    return df


def enmascarar_pii(df: pd.DataFrame) -> pd.DataFrame:
    """T6 - Enmascara datos personales sensibles (PII)."""
    # cc_num: mostrar solo últimos 4 dígitos
    df["cc_num"] = df["cc_num"].astype(str).str[-4:].apply(lambda x: f"****{x}")
    # Eliminar columnas PII no necesarias para el modelo
    cols_pii = ["first", "last", "street", "trans_num"]
    df = df.drop(columns=[c for c in cols_pii if c in df.columns])
    log.info(f"[T6] PII enmascarada: cc_num truncado, columnas eliminadas: {cols_pii}")
    return df


def reporte_final(df_antes: pd.DataFrame, df_despues: pd.DataFrame) -> None:
    """Resumen comparativo antes/después."""
    log.info("\n" + "=" * 60)
    log.info("REPORTE COMPARATIVO")
    log.info("=" * 60)
    log.info(f"  Filas antes    : {len(df_antes):,}")
    log.info(f"  Filas después  : {len(df_despues):,}")
    log.info(f"  Cols antes     : {df_antes.shape[1]}")
    log.info(f"  Cols después   : {df_despues.shape[1]}")
    log.info(f"  Cols nuevas    : {set(df_despues.columns) - set(df_antes.columns)}")
    log.info(f"  Cols eliminadas: {set(df_antes.columns) - set(df_despues.columns)}")
    nulos = df_despues.isnull().sum().sum()
    log.info(f"  Nulos post-limpieza: {nulos}")


def guardar_clean(df: pd.DataFrame) -> None:
    """Guarda dataset limpio con timestamp y versión latest."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    df.to_csv(os.path.join(OUT_DIR, f"fraud_clean_{ts}.csv"), index=False)
    df.to_csv(os.path.join(OUT_DIR, "fraud_clean_latest.csv"), index=False)
    log.info(f"\n✅ Dataset limpio guardado en data/clean/")


def main():
    df_raw   = cargar_raw(INPUT_PATH)
    df_antes = df_raw.copy()

    # Limpieza
    df = eliminar_columna_indice(df_raw)
    df = eliminar_duplicados(df)
    df = estandarizar_texto(df)
    df = winsorizacion_amt(df)

    # Transformación
    df = convertir_fechas(df)
    df = calcular_edad(df)
    df = crear_age_group(df)
    df = extraer_features_tiempo(df)
    df = mapear_gender(df)
    df = enmascarar_pii(df)

    reporte_final(df_antes, df)
    guardar_clean(df)

    log.info("\n✅ ETAPA 2 - LIMPIEZA Y TRANSFORMACIÓN COMPLETADA")
    log.info("=" * 60)
    return df


if __name__ == "__main__":
    main()