# Documentación Completa

## Instalación Detallada

### 1. Preparar Entorno
```bash
git clone <tu-repositorio>
cd telecom_analisis_py
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate  # Windows
pip install -r requirements.txt


# GUÍA DE CONFIGURACIÓN

## 1. Instalación de dependencias
```bash
pip install -r requirements.txt
python -m spacy download es_core_news_sm
```

## 2. Configuración de APIs

### Twitter API v2
1. Crear cuenta de desarrollador en https://developer.twitter.com
2. Crear app y obtener:
   - Bearer Token
   - API Key
   - API Secret Key
   - Access Token
   - Access Token Secret

### Reddit API
1. Crear app en https://www.reddit.com/prefs/apps
2. Obtener:
   - Client ID
   - Client Secret
   - User Agent

### Facebook API (Opcional)
1. Crear app en https://developers.facebook.com
2. Obtener Access Token para páginas públicas

## 3. Estructura de archivos
```
proyecto/
├── main.py                    # Archivo principal
├── requirements.txt           # Dependencias
├── config.json               # Configuración de APIs (no incluir en git)
├── data/                     # Carpeta para datos
│   ├── raw/                 # Datos sin procesar
│   ├── processed/           # Datos procesados
│   └── exports/             # Archivos para Power BI
├── models/                   # Modelos entrenados
├── visualizations/           # Gráficos generados
└── logs/                    # Archivos de log

## 4. Configuración de credenciales (config.json)
```json
{
    "twitter": {
        "bearer_token": "tu_bearer_token",
        "api_key": "tu_api_key",
        "api_secret": "tu_api_secret",
        "access_token": "tu_access_token",
        "access_token_secret": "tu_access_token_secret"
    },
    "reddit": {
        "client_id": "tu_client_id",
        "client_secret": "tu_client_secret",
        "user_agent": "TelecomAnalyzer/1.0"
    }
}
```

## 5. Ejecución del programa
```bash
python main.py
```

## 6. Archivos de salida
- datos_comentarios_2020_2024.xlsx: Dataset completo
- metricas_modelos.csv: Comparación de modelos
- sentimientos_por_proveedor.csv: Análisis por proveedor
- temas_por_proveedor.csv: Patrones temáticos
- *.html: Visualizaciones interactivas

## 7. Importación en Power BI
1. Abrir Power BI Desktop
2. Obtener datos > Texto/CSV
3. Importar los archivos CSV generados
4. Crear relaciones entre tablas
5. Diseñar dashboards con los datos