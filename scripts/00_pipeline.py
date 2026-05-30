"""
=============================================================================
PIPELINE DE DATOS - CREDIT CARD FRAUD DETECTION
Orquestador Principal
=============================================================================
Proyecto  : Detección de Fraude en Transacciones con Tarjeta de Crédito
Asignatura: ITY1101 - Gestión de Datos para IA
Integrantes: Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado
=============================================================================
Ejecuta el pipeline completo en orden:
    1. Ingesta
    2. Limpieza y Transformación
    3. Validación Estructural y Semántica
    4. Carga a Base de Datos
=============================================================================
"""

import os
import sys
import logging
import importlib
from datetime import datetime

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "00_pipeline.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

# Agregar carpeta scripts al path para importar módulos
sys.path.insert(0, os.path.dirname(__file__))

# ── Etapas del pipeline ───────────────────────────────────────────────────────
ETAPAS = [
    ("01_ingesta",    "Ingesta de Datos"),
    ("02_limpieza",   "Limpieza y Transformación"),
    ("03_validacion", "Validación Estructural y Semántica"),
    ("04_carga",      "Carga a Base de Datos"),
]


def ejecutar_pipeline():
    inicio_total = datetime.now()

    log.info("=" * 60)
    log.info("  PIPELINE CREDIT CARD FRAUD DETECTION")
    log.info(f"  Inicio: {inicio_total.strftime('%Y-%m-%d %H:%M:%S')}")
    log.info("=" * 60)

    resultados = []

    for modulo_nombre, etapa_nombre in ETAPAS:
        log.info(f"\n{'='*60}")
        log.info(f"  EJECUTANDO: {etapa_nombre}")
        log.info(f"{'='*60}")

        inicio_etapa = datetime.now()

        try:
            modulo = importlib.import_module(modulo_nombre)
            modulo.main()
            duracion = (datetime.now() - inicio_etapa).total_seconds()
            resultados.append((etapa_nombre, "✅ OK", duracion))
            log.info(f"\n  → Completada en {duracion:.2f} seg")

        except Exception as e:
            duracion = (datetime.now() - inicio_etapa).total_seconds()
            resultados.append((etapa_nombre, f"❌ ERROR: {e}", duracion))
            log.error(f"\n  → ERROR: {e}")
            log.error("  Pipeline detenido. Corregir antes de continuar.")
            break

    # Resumen final
    duracion_total = (datetime.now() - inicio_total).total_seconds()

    log.info("\n" + "=" * 60)
    log.info("  RESUMEN FINAL")
    log.info("=" * 60)
    for etapa, estado, dur in resultados:
        log.info(f"  {estado}  {etapa:<45} ({dur:.2f} seg)")
    log.info(f"\n  Tiempo total: {duracion_total:.2f} segundos")
    log.info("=" * 60)


if __name__ == "__main__":
    ejecutar_pipeline()