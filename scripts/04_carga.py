"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Etapa 4: Carga de Datos a Base de Datos
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
"""

import os
import sqlite3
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
        logging.FileHandler(os.path.join(LOG_DIR, "04_carga.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
INPUT_PATH = os.path.join(BASE_DIR, "..", "data", "validated", "fraud_validated_latest.csv")
DB_PATH    = os.path.join(BASE_DIR, "..", "data", "fraud.db")

# ── DDL ───────────────────────────────────────────────────────────────────────
DDL_TRANSACCIONES = """
CREATE TABLE IF NOT EXISTS transacciones (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    cc_num           TEXT,
    merchant         TEXT,
    category         TEXT,
    amt              REAL    NOT NULL CHECK(amt > 0),
    gender           INTEGER NOT NULL CHECK(gender IN (0, 1)),
    city             TEXT,
    state            TEXT,
    zip              INTEGER,
    lat              REAL,
    long             REAL,
    city_pop         INTEGER,
    job              TEXT,
    dob              TEXT,
    unix_time        INTEGER,
    merch_lat        REAL,
    merch_long       REAL,
    is_fraud         INTEGER NOT NULL CHECK(is_fraud IN (0, 1)),
    age              INTEGER CHECK(age BETWEEN 18 AND 100),
    age_group        TEXT,
    trans_hour       INTEGER CHECK(trans_hour BETWEEN 0 AND 23),
    trans_dayofweek  INTEGER CHECK(trans_dayofweek BETWEEN 0 AND 6),
    fecha_carga      TEXT    NOT NULL
);
"""

DDL_LOG_CARGA = """
CREATE TABLE IF NOT EXISTS log_carga (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_carga    TEXT    NOT NULL,
    filas_cargadas INTEGER,
    filas_fallidas INTEGER,
    duracion_seg   REAL,
    estado         TEXT
);
"""


def conectar(db_path: str) -> sqlite3.Connection:
    """Crea o conecta a la base de datos SQLite."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    log.info(f"Conexión establecida: {os.path.abspath(db_path)}")
    return conn


def crear_tablas(conn: sqlite3.Connection) -> None:
    """Crea las tablas si no existen."""
    conn.execute(DDL_TRANSACCIONES)
    conn.execute(DDL_LOG_CARGA)
    conn.commit()
    log.info("Tablas creadas/verificadas: 'transacciones', 'log_carga'")


def preparar_df(df: pd.DataFrame) -> pd.DataFrame:
    """Selecciona y ordena columnas según el esquema de la tabla."""
    df = df.copy()

    # Agregar timestamp de carga
    df["fecha_carga"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Convertir dob a string si es datetime
    if "dob" in df.columns:
        df["dob"] = df["dob"].astype(str)

    # Columnas de la tabla en orden
    columnas = [
        "cc_num", "merchant", "category", "amt", "gender",
        "city", "state", "zip", "lat", "long", "city_pop",
        "job", "dob", "unix_time", "merch_lat", "merch_long",
        "is_fraud", "age", "age_group", "trans_hour",
        "trans_dayofweek", "fecha_carga"
    ]

    presentes = [c for c in columnas if c in df.columns]
    return df[presentes]


def cargar_datos(conn: sqlite3.Connection, df: pd.DataFrame) -> dict:
    """Carga los datos con manejo de errores por fila."""
    inicio    = datetime.now()
    cargadas  = 0
    fallidas  = 0

    cursor = conn.cursor()
    columnas      = ", ".join(df.columns)
    placeholders  = ", ".join(["?" for _ in df.columns])
    sql = f"INSERT INTO transacciones ({columnas}) VALUES ({placeholders})"

    for idx, row in df.iterrows():
        try:
            cursor.execute(sql, tuple(row))
            cargadas += 1
        except sqlite3.IntegrityError as e:
            fallidas += 1
            if fallidas <= 5:
                log.warning(f"  Fila {idx} rechazada: {e}")
        except Exception as e:
            fallidas += 1
            log.error(f"  Error en fila {idx}: {e}")

    conn.commit()
    duracion = (datetime.now() - inicio).total_seconds()

    metricas = {
        "cargadas": cargadas,
        "fallidas": fallidas,
        "duracion": round(duracion, 3),
        "estado":   "OK" if fallidas == 0 else "PARCIAL"
    }

    log.info(f"\n[CARGA] Filas cargadas : {cargadas:,}")
    log.info(f"[CARGA] Filas fallidas  : {fallidas:,}")
    log.info(f"[CARGA] Duración        : {duracion:.3f} seg")
    log.info(f"[CARGA] Estado          : {metricas['estado']}")

    return metricas


def registrar_log(conn: sqlite3.Connection, metricas: dict) -> None:
    """Registra métricas de la carga en tabla de auditoría."""
    conn.execute("""
        INSERT INTO log_carga (fecha_carga, filas_cargadas, filas_fallidas, duracion_seg, estado)
        VALUES (?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        metricas["cargadas"],
        metricas["fallidas"],
        metricas["duracion"],
        metricas["estado"]
    ))
    conn.commit()
    log.info("Métricas registradas en tabla 'log_carga'")


def verificar_carga(conn: sqlite3.Connection) -> None:
    """Consultas de verificación post-carga."""
    log.info("\n--- VERIFICACIÓN POST-CARGA ---")

    total = conn.execute("SELECT COUNT(*) FROM transacciones").fetchone()[0]
    log.info(f"  Total registros en BD : {total:,}")

    fraudes = conn.execute("""
        SELECT is_fraud, COUNT(*) as n FROM transacciones GROUP BY is_fraud
    """).fetchall()
    log.info("  Distribución is_fraud:")
    for val, n in fraudes:
        log.info(f"    is_fraud={val} : {n:,} ({n/total*100:.2f}%)")

    top_cat = conn.execute("""
        SELECT category, COUNT(*) as n FROM transacciones
        GROUP BY category ORDER BY n DESC LIMIT 5
    """).fetchall()
    log.info("  Top 5 categorías:")
    for cat, n in top_cat:
        log.info(f"    {cat:<20}: {n:,}")

    amt_stats = conn.execute("""
        SELECT MIN(amt), MAX(amt), AVG(amt) FROM transacciones
    """).fetchone()
    log.info(f"  Monto — Min: ${amt_stats[0]:.2f} | Max: ${amt_stats[1]:.2f} | Avg: ${amt_stats[2]:.2f}")

    ultimo_log = conn.execute("""
        SELECT * FROM log_carga ORDER BY id DESC LIMIT 1
    """).fetchone()
    log.info(f"\n  Último log_carga: {ultimo_log}")


def main():
    log.info("=" * 60)
    log.info("INICIO ETAPA 4 - CARGA A BASE DE DATOS")
    log.info("=" * 60)

    df = pd.read_csv(INPUT_PATH)
    log.info(f"Dataset validado cargado: {df.shape[0]:,} filas x {df.shape[1]} columnas")

    df = preparar_df(df)
    log.info(f"DataFrame preparado: {df.shape[1]} columnas seleccionadas")

    conn = conectar(DB_PATH)
    crear_tablas(conn)
    metricas = cargar_datos(conn, df)
    registrar_log(conn, metricas)
    verificar_carga(conn)
    conn.close()

    if metricas["estado"] == "OK":
        log.info("\n✅ ETAPA 4 - CARGA COMPLETADA EXITOSAMENTE")
    else:
        log.warning(f"\n⚠️  CARGA PARCIAL: {metricas['fallidas']:,} filas rechazadas")

    log.info("=" * 60)


if __name__ == "__main__":
    main()