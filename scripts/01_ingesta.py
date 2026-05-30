"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Etapa 1: Ingesta de Datos
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
"""

import os
import logging
import pandas as pd
from datetime import datetime

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "01_ingesta.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE_DIR, "..", "data", "raw", "02_fraudTest.csv")
OUT_DIR  = os.path.join(BASE_DIR, "..", "data", "raw")


def cargar_dataset(ruta: str) -> pd.DataFrame:
    """Carga el CSV original sin modificarlo."""
    log.info("=" * 60)
    log.info("INICIO ETAPA 1 - INGESTA DE DATOS")
    log.info("=" * 60)
    log.info(f"Fuente: {os.path.abspath(ruta)}")

    if not os.path.exists(ruta):
        log.error(f"Archivo no encontrado: {ruta}")
        raise FileNotFoundError(ruta)

    df = pd.read_csv(ruta)
    log.info(f"Dataset cargado: {df.shape[0]:,} filas x {df.shape[1]} columnas")
    return df


def diagnostico(df: pd.DataFrame) -> None:
    """Diagnóstico completo del dataset crudo."""
    log.info("-" * 60)
    log.info("DIAGNÓSTICO INICIAL")
    log.info("-" * 60)

    # Tipos de dato
    log.info("Tipos de dato por columna:")
    for col, dtype in df.dtypes.items():
        log.info(f"  {col:<25} -> {dtype}")

    # Nulos
    log.info("\nValores nulos por columna:")
    for col, n in df.isnull().sum().items():
        log.info(f"  {col:<25}: {n:>6}  {'⚠️' if n > 0 else 'OK'}")

    # Duplicados
    dup = df.duplicated().sum()
    log.info(f"\nRegistros duplicados: {dup} {'⚠️' if dup > 0 else '[OK]'}")

    # Estadísticas numéricas
    log.info(f"\nEstadísticas numéricas:\n{df.describe().to_string()}")

    # Categorías
    log.info("\nValores únicos en columnas categóricas:")
    for col in ["category", "gender", "state"]:
        log.info(f"  {col}: {df[col].unique().tolist()}")

    # Target
    log.info("\nDistribución target (is_fraud):")
    for val, cnt in df["is_fraud"].value_counts().items():
        log.info(f"  is_fraud={val}: {cnt:,} ({cnt/len(df)*100:.2f}%)")

    # Alertas
    log.info("\nALERTAS DETECTADAS:")
    alertas = []

    if "Unnamed: 0" in df.columns:
        alertas.append("Columna 'Unnamed: 0' presente (índice duplicado, eliminar)")

    amt_out = (df["amt"] > 10000).sum()
    if amt_out > 0:
        alertas.append(f"Montos extremos (amt > $10.000): {amt_out} registros")

    alertas.append(f"Dataset desbalanceado: solo {df['is_fraud'].mean()*100:.2f}% son fraudes")
    alertas.append(f"'trans_date_trans_time' está como string, requiere conversión a datetime")
    alertas.append(f"'dob' está como string, requiere conversión para calcular edad")
    alertas.append(f"Columnas PII presentes: first, last, street, cc_num (requieren enmascaramiento)")

    for a in alertas:
        log.info(f"  ⚠️  {a}")

    log.info(f"\nTotal alertas: {len(alertas)}")


def guardar_snapshot(df: pd.DataFrame) -> None:
    """Guarda copia con timestamp para trazabilidad."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join(OUT_DIR, f"fraud_raw_snapshot_{ts}.csv")
    df.to_csv(ruta, index=False)
    log.info(f"\nSnapshot guardado: {ruta}")


def main():
    df = cargar_dataset(RAW_PATH)
    diagnostico(df)
    guardar_snapshot(df)
    log.info("\n✅ ETAPA 1 - INGESTA COMPLETADA")
    log.info("=" * 60)
    return df


if __name__ == "__main__":
    main()