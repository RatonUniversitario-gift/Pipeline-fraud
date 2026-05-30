"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Etapa 3: Validación Estructural y Semántica
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
Validaciones Estructurales:
    V-EST-01: Columnas requeridas presentes
    V-EST-02: Tipos de dato correctos
    V-EST-03: 'amt' dentro de rango válido (> 0)
    V-EST-04: 'age' dentro de rango válido (18-100)
    V-EST-05: 'trans_hour' entre 0 y 23
    V-EST-06: Sin nulos en columnas críticas
    V-EST-07: 'gender' solo contiene 0 y 1

Validaciones Semánticas:
    V-SEM-01: 'is_fraud' solo contiene 0 y 1
    V-SEM-02: Coordenadas geográficas en rango válido
    V-SEM-03: 'trans_dayofweek' entre 0 y 6
    V-SEM-04: Si 'amt' > P99 entonces revisar is_fraud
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
        logging.FileHandler(os.path.join(LOG_DIR, "03_validacion.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
INPUT_PATH   = os.path.join(BASE_DIR, "..", "data", "clean", "fraud_clean_latest.csv")
VALID_DIR    = os.path.join(BASE_DIR, "..", "data", "validated")
os.makedirs(VALID_DIR, exist_ok=True)

# ── Esquema esperado ──────────────────────────────────────────────────────────
COLUMNAS_REQUERIDAS = [
    "cc_num", "merchant", "category", "amt", "gender",
    "city", "state", "zip", "lat", "long", "city_pop",
    "job", "dob", "unix_time", "merch_lat", "merch_long",
    "is_fraud", "age", "age_group", "trans_hour", "trans_dayofweek"
]

CATEGORIAS_VALIDAS = [
    "personal_care", "health_fitness", "misc_pos", "travel",
    "kids_pets", "shopping_pos", "food_dining", "home",
    "entertainment", "shopping_net", "misc_net", "grocery_pos",
    "gas_transport", "grocery_net"
]


# ── Clase acumuladora de resultados ───────────────────────────────────────────
class ResultadoValidacion:
    def __init__(self):
        self.ok       = []
        self.warnings = []
        self.errores  = []

    def agregar_ok(self, codigo, mensaje):
        self.ok.append((codigo, mensaje))
        log.info(f"  ✅ [{codigo}] {mensaje}")

    def agregar_warning(self, codigo, mensaje):
        self.warnings.append((codigo, mensaje))
        log.warning(f"  ⚠️  [{codigo}] {mensaje}")

    def agregar_error(self, codigo, mensaje):
        self.errores.append((codigo, mensaje))
        log.error(f"  ❌ [{codigo}] {mensaje}")

    def resumen(self):
        log.info("\n" + "=" * 60)
        log.info("RESUMEN DE VALIDACIÓN")
        log.info("=" * 60)
        log.info(f"  OK       : {len(self.ok)}")
        log.info(f"  Warnings : {len(self.warnings)}")
        log.info(f"  Errores  : {len(self.errores)}")
        if self.errores:
            log.error("\n  ERRORES CRÍTICOS:")
            for cod, msg in self.errores:
                log.error(f"    [{cod}] {msg}")
        if self.warnings:
            log.warning("\n  ADVERTENCIAS:")
            for cod, msg in self.warnings:
                log.warning(f"    [{cod}] {msg}")
        return len(self.errores) == 0


# ── Validaciones Estructurales ────────────────────────────────────────────────

def validar_columnas(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-01: Columnas requeridas presentes."""
    faltantes = [c for c in COLUMNAS_REQUERIDAS if c not in df.columns]
    if faltantes:
        rv.agregar_error("V-EST-01", f"Columnas faltantes: {faltantes}")
    else:
        rv.agregar_ok("V-EST-01", f"Todas las columnas requeridas presentes ({len(COLUMNAS_REQUERIDAS)})")


def validar_tipos(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-02: Tipos de dato correctos en columnas clave."""
    esperados = {
        "amt":            "float",
        "is_fraud":       "int",
        "age":            "int",
        "trans_hour":     "int",
        "trans_dayofweek":"int",
        "gender":         "int",
        "city_pop":       "int",
    }
    errores = []
    for col, tipo_esp in esperados.items():
        if col not in df.columns:
            continue
        tipo_real = str(df[col].dtype)
        if not tipo_real.startswith(tipo_esp[:3]):
            errores.append(f"'{col}': esperado {tipo_esp}, encontrado {tipo_real}")
    if errores:
        for e in errores:
            rv.agregar_warning("V-EST-02", e)
    else:
        rv.agregar_ok("V-EST-02", "Tipos de dato correctos en columnas clave")


def validar_amt(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-03: Monto de transacción debe ser mayor a 0."""
    invalidos = (df["amt"] <= 0).sum()
    if invalidos > 0:
        rv.agregar_error("V-EST-03", f"'amt' <= 0: {invalidos:,} registros inválidos")
    else:
        rv.agregar_ok("V-EST-03", f"Todos los montos son > 0")


def validar_age(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-04: Edad entre 18 y 100."""
    fuera = ((df["age"] < 18) | (df["age"] > 100)).sum()
    if fuera > 0:
        rv.agregar_warning("V-EST-04", f"Edades fuera de [18-100]: {fuera:,} registros")
    else:
        rv.agregar_ok("V-EST-04", "Todas las edades en rango [18-100]")


def validar_trans_hour(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-05: Hora de transacción entre 0 y 23."""
    fuera = ((df["trans_hour"] < 0) | (df["trans_hour"] > 23)).sum()
    if fuera > 0:
        rv.agregar_error("V-EST-05", f"'trans_hour' fuera de [0-23]: {fuera:,} registros")
    else:
        rv.agregar_ok("V-EST-05", "Todas las horas en rango [0-23]")


def validar_nulos_criticos(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-06: Sin nulos en columnas críticas."""
    criticas = ["amt", "is_fraud", "age", "gender", "category", "trans_hour"]
    for col in criticas:
        if col not in df.columns:
            continue
        n = df[col].isnull().sum()
        if n > 0:
            rv.agregar_error("V-EST-06", f"Nulos en columna crítica '{col}': {n:,}")
        else:
            rv.agregar_ok("V-EST-06", f"Sin nulos en '{col}'")


def validar_gender(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-EST-07: 'gender' solo contiene 0 y 1."""
    invalidos = (~df["gender"].isin([0, 1])).sum()
    if invalidos > 0:
        rv.agregar_error("V-EST-07", f"'gender' con valores fuera de [0,1]: {invalidos:,}")
    else:
        rv.agregar_ok("V-EST-07", "'gender' solo contiene 0 y 1")


# ── Validaciones Semánticas ───────────────────────────────────────────────────

def validar_is_fraud(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-SEM-01: 'is_fraud' solo puede ser 0 o 1."""
    invalidos = (~df["is_fraud"].isin([0, 1])).sum()
    if invalidos > 0:
        rv.agregar_error("V-SEM-01", f"'is_fraud' con valores fuera de [0,1]: {invalidos:,}")
    else:
        rv.agregar_ok("V-SEM-01", "Variable target 'is_fraud' solo contiene 0 y 1")


def validar_coordenadas(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-SEM-02: Coordenadas geográficas en rango válido."""
    lat_inv  = ((df["lat"] < -90)  | (df["lat"] > 90)).sum()
    long_inv = ((df["long"] < -180) | (df["long"] > 180)).sum()
    mlat_inv  = ((df["merch_lat"] < -90)  | (df["merch_lat"] > 90)).sum()
    mlong_inv = ((df["merch_long"] < -180) | (df["merch_long"] > 180)).sum()

    total = lat_inv + long_inv + mlat_inv + mlong_inv
    if total > 0:
        rv.agregar_error("V-SEM-02", f"Coordenadas fuera de rango: {total:,} registros")
    else:
        rv.agregar_ok("V-SEM-02", "Todas las coordenadas en rango geográfico válido")


def validar_dayofweek(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """V-SEM-03: 'trans_dayofweek' entre 0 y 6."""
    fuera = ((df["trans_dayofweek"] < 0) | (df["trans_dayofweek"] > 6)).sum()
    if fuera > 0:
        rv.agregar_error("V-SEM-03", f"'trans_dayofweek' fuera de [0-6]: {fuera:,}")
    else:
        rv.agregar_ok("V-SEM-03", "'trans_dayofweek' en rango válido [0-6]")


def validar_fraude_monto(df: pd.DataFrame, rv: ResultadoValidacion) -> None:
    """
    V-SEM-04: Alerta si hay transacciones con monto = P99 (máximo post-winsorización)
    que NO están marcadas como fraude. Regla de negocio: montos extremos
    son sospechosos y deben ser revisados manualmente.
    """
    p99 = df["amt"].max()  # tras winsorización, el max es el P99
    sospechosas = df[(df["amt"] == p99) & (df["is_fraud"] == 0)].shape[0]
    if sospechosas > 0:
        rv.agregar_warning("V-SEM-04",
            f"{sospechosas:,} transacciones con monto máximo (${p99:.2f}) no marcadas como fraude")
    else:
        rv.agregar_ok("V-SEM-04", "Transacciones de monto máximo revisadas correctamente")


# ── Separación válidos/inválidos ──────────────────────────────────────────────

def separar_registros(df: pd.DataFrame) -> tuple:
    """Separa registros válidos de inválidos según criterios críticos."""
    mascara = pd.Series(False, index=df.index)

    if "amt" in df.columns:
        mascara |= (df["amt"] <= 0)
    if "age" in df.columns:
        mascara |= (df["age"] < 18) | (df["age"] > 100)
    if "trans_hour" in df.columns:
        mascara |= (df["trans_hour"] < 0) | (df["trans_hour"] > 23)
    if "is_fraud" in df.columns:
        mascara |= ~df["is_fraud"].isin([0, 1])

    df_invalido = df[mascara].copy()
    df_valido   = df[~mascara].copy()

    log.info(f"\n[SEPARACIÓN] Registros válidos  : {len(df_valido):,}")
    log.info(f"[SEPARACIÓN] Registros inválidos : {len(df_invalido):,}")

    return df_valido, df_invalido


def guardar_resultados(df_valido: pd.DataFrame, df_invalido: pd.DataFrame) -> None:
    """Guarda datasets válido e inválido."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    df_valido.to_csv(os.path.join(VALID_DIR, f"fraud_validated_{ts}.csv"), index=False)
    df_valido.to_csv(os.path.join(VALID_DIR, "fraud_validated_latest.csv"), index=False)
    log.info(f"\n✅ Dataset validado guardado en data/validated/")

    if len(df_invalido) > 0:
        df_invalido.to_csv(os.path.join(VALID_DIR, f"fraud_invalid_{ts}.csv"), index=False)
        log.warning(f"⚠️  Dataset inválido guardado: {len(df_invalido):,} registros")
    else:
        log.info("✅ Sin registros inválidos detectados")


def main():
    log.info("=" * 60)
    log.info("INICIO ETAPA 3 - VALIDACIÓN ESTRUCTURAL Y SEMÁNTICA")
    log.info("=" * 60)

    df = pd.read_csv(INPUT_PATH)
    log.info(f"Dataset cargado: {df.shape[0]:,} filas x {df.shape[1]} columnas")

    rv = ResultadoValidacion()

    # Estructurales
    log.info("\n--- VALIDACIONES ESTRUCTURALES ---")
    validar_columnas(df, rv)
    validar_tipos(df, rv)
    validar_amt(df, rv)
    validar_age(df, rv)
    validar_trans_hour(df, rv)
    validar_nulos_criticos(df, rv)
    validar_gender(df, rv)

    # Semánticas
    log.info("\n--- VALIDACIONES SEMÁNTICAS ---")
    validar_is_fraud(df, rv)
    validar_coordenadas(df, rv)
    validar_dayofweek(df, rv)
    validar_fraude_monto(df, rv)

    # Separar y guardar
    df_valido, df_invalido = separar_registros(df)
    guardar_resultados(df_valido, df_invalido)

    aprobado = rv.resumen()

    if aprobado:
        log.info("\n✅ ETAPA 3 - VALIDACIÓN COMPLETADA SIN ERRORES CRÍTICOS")
    else:
        log.error("\n❌ ETAPA 3 - ERRORES CRÍTICOS. REVISAR ANTES DE CONTINUAR.")

    log.info("=" * 60)
    return df_valido


if __name__ == "__main__":
    main()