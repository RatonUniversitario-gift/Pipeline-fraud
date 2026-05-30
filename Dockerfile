# ─── Imagen base ───────────────────────────────────────────────────
FROM python:3.12-slim

# ─── Metadata ──────────────────────────────────────────────────────
LABEL project="Credit Card Fraud Detection Pipeline"
LABEL authors="Ignacio Pizarro, Lucas Quitral, Gabriel Astorga, Aracelly Salgado"
LABEL course="ITY1101 - Gestión de Datos para IA"

# ─── Directorio de trabajo ─────────────────────────────────────────
WORKDIR /app

# ─── Copiar archivos ───────────────────────────────────────────────
COPY requirements.txt .
COPY scripts/ ./scripts/
COPY data/raw/02_fraudTest.csv ./data/raw/

# ─── Crear carpetas necesarias ─────────────────────────────────────
RUN mkdir -p data/clean data/validated logs

# ─── Instalar dependencias ─────────────────────────────────────────
RUN pip install --no-cache-dir -r requirements.txt

# ─── Ejecutar pipeline ─────────────────────────────────────────────
CMD ["python", "scripts/00_pipeline.py"]