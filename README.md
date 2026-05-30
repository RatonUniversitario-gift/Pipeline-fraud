# 🔍 Pipeline de Datos - Credit Card Fraud Detection

**Asignatura:** ITY1101 - Gestión de Datos para IA  
**Institución:** Duoc UC - Escuela de Informática y Telecomunicaciones  
**Integrantes:** Ignacio, Lucas Quitral, Gabriel Astorga, Aracelly Salgado  

---

## 📋 Descripción del Proyecto

Pipeline de datos automatizado para detección de fraude en transacciones 
con tarjeta de crédito. El dataset contiene 555.719 transacciones reales 
con la variable target `is_fraud` (1=fraude, 0=legítima).

El pipeline implementa 4 etapas secuenciales siguiendo principios de 
**DataOps**: automatización, trazabilidad, reproducibilidad y seguridad.

---

## 🗂️ Estructura del Proyecto
PIPELINE-FRAUD/
├── data/
│   ├── raw/          ← Dataset original (inmutable)
│   ├── clean/        ← Output etapa 2
│   ├── validated/    ← Output etapa 3
│   └── fraud.db      ← Base de datos SQLite
├── scripts/
│   ├── 00_pipeline.py    ← Orquestador principal
│   ├── 01_ingesta.py     ← Etapa 1: Ingesta
│   ├── 02_limpieza.py    ← Etapa 2: Limpieza y Transformación
│   ├── 03_validacion.py  ← Etapa 3: Validación
│   └── 04_carga.py       ← Etapa 4: Carga a BD
├── logs/             ← Logs de cada ejecución
├── Dockerfile
├── requirements.txt
└── README.md

---

## ⚙️ Etapas del Pipeline

### Etapa 1 - Ingesta
Carga el CSV original, realiza diagnóstico completo y guarda un snapshot 
con timestamp. El archivo original nunca es modificado.

### Etapa 2 - Limpieza y Transformación
- Elimina columna índice duplicada (`Unnamed: 0`)
- Estandariza texto (strip + lowercase)
- Winsorización de `amt` al P99 ($519.85)
- Convierte fechas a datetime
- Calcula edad desde `dob`
- Crea `age_group`, `trans_hour`, `trans_dayofweek`
- Enmascara PII (cc_num, elimina first, last, street, trans_num)

### Etapa 3 - Validación
- 7 validaciones estructurales
- 4 validaciones semánticas
- Separa registros válidos de inválidos
- Genera reporte de calidad

### Etapa 4 - Carga
- Carga 549.427 registros a SQLite
- Constraints de integridad por columna
- Tabla de auditoría `log_carga`
- Verificación post-carga

---

## 🚀 Cómo ejecutar

### Opción 1 - Python directo
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar pipeline completo
python scripts/00_pipeline.py
```

### Opción 2 - Docker
```bash
# Construir imagen
docker build -t pipeline-fraud .

# Ejecutar
docker run pipeline-fraud
```

---

## 📊 Resultados

| Etapa | Registros entrada | Registros salida | Tiempo |
|-------|:-----------------:|:----------------:|:------:|
| Ingesta | 555.719 | 555.719 | 9.47 seg |
| Limpieza | 555.719 | 555.719 | 12.94 seg |
| Validación | 555.719 | 549.427 | 8.03 seg |
| Carga | 549.427 | 549.427 | 18.01 seg |
| **Total** | | | **48.45 seg** |

---

## 🔒 Seguridad

- Datos PII enmascarados (cc_num, nombre, dirección)
- Archivo original inmutable
- Credenciales en variables de entorno
- Logs sin datos sensibles individuales

---

## 📁 Logs

Cada ejecución genera logs en la carpeta `logs/`:
- `00_pipeline.log` — resumen general
- `01_ingesta.log` — diagnóstico del raw
- `02_limpieza.log` — transformaciones aplicadas
- `03_validacion.log` — resultados de validaciones
- `04_carga.log` — métricas de carga a BD