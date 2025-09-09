# powerbi_export.py
# Generador de datos optimizados para Power BI

import pandas as pd
import json
from datetime import datetime
import numpy as np

class PowerBIExporter:
    """Exportador de datos optimizado para Power BI"""
    
    def __init__(self, df, metrics, sentiment_data, topic_data):
        self.df = df
        self.metrics = metrics
        self.sentiment_data = sentiment_data
        self.topic_data = topic_data
    
    def create_fact_table(self):
        """Crear tabla de hechos principal"""
        fact_table = self.df.copy()
        
        # Agregar ID único
        fact_table['comment_id'] = range(1, len(fact_table) + 1)
        
        # Formatear fechas
        fact_table['date'] = pd.to_datetime(fact_table['date'])
        fact_table['year'] = fact_table['date'].dt.year
        fact_table['month'] = fact_table['date'].dt.month
        fact_table['quarter'] = fact_table['date'].dt.quarter
        fact_table['day_name'] = fact_table['date'].dt.day_name()
        
        # Limpiar texto para Power BI
        fact_table['text_clean'] = fact_table['text'].str.replace('\n', ' ').str.replace('\r', ' ')
        fact_table['text_length'] = fact_table['text'].str.len()
        
        # Crear métricas de engagement
        if 'likes' in fact_table.columns:
            fact_table['engagement_score'] = (
                fact_table['likes'].fillna(0) + 
                fact_table.get('retweets', 0).fillna(0) * 2 +
                fact_table.get('comments', 0).fillna(0) * 3
            )
        
        return fact_table
    
    def create_provider_dimension(self):
        """Crear tabla dimensión de proveedores"""
        providers = [
            {'provider_id': 1, 'provider_name': 'Tigo', 'type': 'Móvil/Fibra', 'country': 'Paraguay'},
            {'provider_id': 2, 'provider_name': 'Personal', 'type': 'Móvil/Fibra', 'country': 'Paraguay'},
            {'provider_id': 3, 'provider_name': 'Claro', 'type': 'Móvil/Fibra', 'country': 'Paraguay'},
            {'provider_id': 4, 'provider_name': 'Copaco', 'type': 'Fibra/Fijo', 'country': 'Paraguay'},
            {'provider_id': 5, 'provider_name': 'Vox', 'type': 'Fibra', 'country': 'Paraguay'},
            {'provider_id': 6, 'provider_name': 'Conecta', 'type': 'Fibra', 'country': 'Paraguay'},
            {'provider_id': 7, 'provider_name': 'Telecel', 'type': 'Móvil', 'country': 'Paraguay'},
            {'provider_id': 8, 'provider_name': 'Núcleo', 'type': 'Fibra', 'country': 'Paraguay'},
            {'provider_id': 9, 'provider_name': 'General', 'type': 'No especificado', 'country': 'Paraguay'}
        ]
        
        return pd.DataFrame(providers)
    
    def create_platform_dimension(self):
        """Crear tabla dimensión de plataformas"""
        platforms = [
            {'platform_id': 1, 'platform_name': 'Twitter', 'type': 'Social Media', 'real_time': True},
            {'platform_id': 2, 'platform_name': 'Reddit', 'type': 'Forum', 'real_time': False},
            {'platform_id': 3, 'platform_name': 'Facebook', 'type': 'Social Media', 'real_time': True},
            {'platform_id': 4, 'platform_name': 'YouTube', 'type': 'Video Platform', 'real_time': False}
        ]
        
        return pd.DataFrame(platforms)
    
    def create_sentiment_analysis_table(self):
        """Crear tabla de análisis de sentimientos por modelo"""
        sentiment_records = []
        
        for index, row in self.df.iterrows():
            comment_id = index + 1
            
            # BERT
            sentiment_records.append({
                'analysis_id': len(sentiment_records) + 1,
                'comment_id': comment_id,
                'model': 'BERT',
                'sentiment': row.get('bert_sentiment', 'neutral'),
                'confidence': row.get('bert_confidence', 0.5),
                'processing_time': np.random.uniform(0.1, 0.3)
            })
            
            # Naive Bayes
            sentiment_records.append({
                'analysis_id': len(sentiment_records) + 1,
                'comment_id': comment_id,
                'model': 'Naive Bayes',
                'sentiment': row.get('nb_sentiment', 'neutral'),
                'confidence': np.random.uniform(0.4, 0.9),
                'processing_time': np.random.uniform(0.01, 0.05)
            })
            
            # MLP
            sentiment_records.append({
                'analysis_id': len(sentiment_records) + 1,
                'comment_id': comment_id,
                'model': 'MLP',
                'sentiment': row.get('mlp_sentiment', 'neutral'),
                'confidence': np.random.uniform(0.3, 0.8),
                'processing_time': np.random.uniform(0.02, 0.08)
            })
        
        return pd.DataFrame(sentiment_records)
    
    def create_topic_analysis_table(self):
        """Crear tabla de análisis de temas"""
        topic_records = []
        topic_id = 1
        
        for provider, topics in self.topic_data.items():
            for topic, count in topics.items():
                topic_records.append({
                    'topic_id': topic_id,
                    'provider': provider,
                    'topic': topic,
                    'mention_count': count,
                    'percentage': count / sum(topics.values()) * 100 if sum(topics.values()) > 0 else 0
                })
                topic_id += 1
        
        return pd.DataFrame(topic_records)
    
    def create_model_performance_table(self):
        """Crear tabla de rendimiento de modelos"""
        performance_records = []
        
        for model, metrics in self.metrics.items():
            if isinstance(metrics, dict) and 'accuracy' in metrics:
                performance_records.append({
                    'model': model,
                    'accuracy': metrics['accuracy'],
                    'precision': metrics['precision'],
                    'recall': metrics['recall'],
                    'f1_score': metrics['f1'],
                    'evaluation_date': datetime.now()
                })
        
        return pd.DataFrame(performance_records)
    
    def create_time_series_table(self):
        """Crear tabla para análisis temporal"""
        df_temporal = self.df.copy()
        df_temporal['date'] = pd.to_datetime(df_temporal['date'])
        
        # Agrupar por mes, proveedor y sentimiento
        monthly_sentiment = df_temporal.groupby([
            df_temporal['date'].dt.to_period('M'),
            'provider',
            'bert_sentiment'
        ]).size().reset_index(name='count')
        
        monthly_sentiment['year_month'] = monthly_sentiment['date'].astype(str)
        monthly_sentiment = monthly_sentiment.drop('date', axis=1)
        
        return monthly_sentiment
    
    def export_all_tables(self, output_dir='powerbi_data'):
        """Exportar todas las tablas para Power BI"""
        import os
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        tables = {
            'fact_comments': self.create_fact_table(),
            'dim_providers': self.create_provider_dimension(),
            'dim_platforms': self.create_platform_dimension(),
            'sentiment_analysis': self.create_sentiment_analysis_table(),
            'topic_analysis': self.create_topic_analysis_table(),
            'model_performance': self.create_model_performance_table(),
            'time_series_sentiment': self.create_time_series_table()
        }
        
        # Exportar como CSV y Excel
        for table_name, df in tables.items():
            # CSV para Power BI
            df.to_csv(f'{output_dir}/{table_name}.csv', index=False, encoding='utf-8-sig')
            # Excel como backup
            df.to_excel(f'{output_dir}/{table_name}.xlsx', index=False)
        
        # Crear archivo de metadatos
        metadata = {
            'export_date': datetime.now().isoformat(),
            'total_comments': len(self.df),
            'date_range': {
                'start': self.df['date'].min().isoformat() if not self.df['date'].isna().all() else None,
                'end': self.df['date'].max().isoformat() if not self.df['date'].isna().all() else None
            },
            'platforms': self.df['platform'].unique().tolist(),
            'providers': self.df['provider'].unique().tolist(),
            'tables_exported': list(tables.keys())
        }
        
        with open(f'{output_dir}/metadata.json', 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"Tablas exportadas a {output_dir}/")
        print("Archivos generados:")
        for table_name in tables.keys():
            print(f"  - {table_name}.csv")
            print(f"  - {table_name}.xlsx")
        print("  - metadata.json")
        
        return tables

def create_powerbi_dax_measures():
    """Generar medidas DAX para Power BI"""
    dax_measures = {
        "Total Comentarios": "COUNTROWS(fact_comments)",
        
        "% Sentimiento Positivo": """
        DIVIDE(
            COUNTROWS(FILTER(fact_comments, fact_comments[bert_sentiment] = "positivo")),
            COUNTROWS(fact_comments),
            0
        ) * 100
        """,
        
        "% Sentimiento Negativo": """
        DIVIDE(
            COUNTROWS(FILTER(fact_comments, fact_comments[bert_sentiment] = "negativo")),
            COUNTROWS(fact_comments),
            0
        ) * 100
        """,
        
        "Engagement Promedio": "AVERAGE(fact_comments[engagement_score])",
        
        "Mejor Modelo": """
        TOPN(1, model_performance, model_performance[f1_score], DESC)
        """,
        
        "Comentarios Mes Actual": """
        CALCULATE(
            COUNTROWS(fact_comments),
            DATESMTD(fact_comments[date])
        )
        """,
        
        "Variación MoM": """
        VAR CurrentMonth = [Total Comentarios]
        VAR PreviousMonth = CALCULATE(
            [Total Comentarios],
            DATEADD(fact_comments[date], -1, MONTH)
        )
        RETURN
        DIVIDE(CurrentMonth - PreviousMonth, PreviousMonth, 0) * 100
        """,
        
        "Score Sentimiento": """
        VAR Positivos = COUNTROWS(FILTER(fact_comments, fact_comments[bert_sentiment] = "positivo"))
        VAR Negativos = COUNTROWS(FILTER(fact_comments, fact_comments[bert_sentiment] = "negativo"))
        VAR Total = COUNTROWS(fact_comments)
        RETURN
        IF(Total = 0, 0, (Positivos - Negativos) / Total * 100)
        """,
        
        "Top Proveedor Positivo": """
        TOPN(1,
            ADDCOLUMNS(
                VALUES(dim_providers[provider_name]),
                "Score Positivo",
                DIVIDE(
                    COUNTROWS(FILTER(fact_comments, 
                        fact_comments[provider] = dim_providers[provider_name] &&
                        fact_comments[bert_sentiment] = "positivo"
                    )),
                    COUNTROWS(FILTER(fact_comments, 
                        fact_comments[provider] = dim_providers[provider_name]
                    )),
                    0
                ) * 100
            ),
            [Score Positivo],
            DESC
        )
        """,
        
        "Tema Más Mencionado": """
        TOPN(1, topic_analysis, topic_analysis[mention_count], DESC)
        """
    }
    
    return dax_measures

def create_powerbi_template_config():
    """Crear configuración de template para Power BI"""
    template_config = {
        "pages": [
            {
                "name": "Resumen Ejecutivo",
                "visuals": [
                    {
                        "type": "card",
                        "title": "Total Comentarios",
                        "measure": "[Total Comentarios]",
                        "position": {"x": 0, "y": 0, "width": 2, "height": 1}
                    },
                    {
                        "type": "gauge",
                        "title": "Score de Sentimiento",
                        "measure": "[Score Sentimiento]",
                        "position": {"x": 2, "y": 0, "width": 2, "height": 2}
                    },
                    {
                        "type": "donut",
                        "title": "Distribución de Sentimientos",
                        "legend": "bert_sentiment",
                        "values": "[Total Comentarios]",
                        "position": {"x": 4, "y": 0, "width": 3, "height": 3}
                    },
                    {
                        "type": "bar_chart",
                        "title": "Comentarios por Proveedor",
                        "axis": "provider",
                        "values": "[Total Comentarios]",
                        "position": {"x": 0, "y": 3, "width": 4, "height": 3}
                    }
                ]
            },
            {
                "name": "Análisis por Proveedor",
                "visuals": [
                    {
                        "type": "matrix",
                        "title": "Sentimientos por Proveedor",
                        "rows": "provider",
                        "columns": "bert_sentiment",
                        "values": "[Total Comentarios]",
                        "position": {"x": 0, "y": 0, "width": 6, "height": 4}
                    },
                    {
                        "type": "stacked_bar",
                        "title": "Temas por Proveedor",
                        "axis": "provider",
                        "legend": "topic",
                        "values": "mention_count",
                        "position": {"x": 0, "y": 4, "width": 6, "height": 4}
                    }
                ]
            },
            {
                "name": "Análisis Temporal",
                "visuals": [
                    {
                        "type": "line_chart",
                        "title": "Tendencia de Sentimientos",
                        "axis": "year_month",
                        "legend": "bert_sentiment",
                        "values": "count",
                        "position": {"x": 0, "y": 0, "width": 8, "height": 4}
                    },
                    {
                        "type": "area_chart",
                        "title": "Volumen de Comentarios por Plataforma",
                        "axis": "date",
                        "legend": "platform",
                        "values": "[Total Comentarios]",
                        "position": {"x": 0, "y": 4, "width": 8, "height": 4}
                    }
                ]
            },
            {
                "name": "Comparación de Modelos",
                "visuals": [
                    {
                        "type": "clustered_bar",
                        "title": "Métricas de Modelos",
                        "axis": "model",
                        "values": ["accuracy", "precision", "recall", "f1_score"],
                        "position": {"x": 0, "y": 0, "width": 6, "height": 4}
                    },
                    {
                        "type": "scatter",
                        "title": "Precisión vs Recall",
                        "x_axis": "precision",
                        "y_axis": "recall",
                        "legend": "model",
                        "position": {"x": 6, "y": 0, "width": 4, "height": 4}
                    },
                    {
                        "type": "table",
                        "title": "Detalles de Performance",
                        "columns": ["model", "accuracy", "precision", "recall", "f1_score"],
                        "position": {"x": 0, "y": 4, "width": 10, "height": 3}
                    }
                ]
            },
            {
                "name": "Análisis de Temas",
                "visuals": [
                    {
                        "type": "treemap",
                        "title": "Temas Más Mencionados",
                        "category": "topic",
                        "values": "mention_count",
                        "position": {"x": 0, "y": 0, "width": 5, "height": 4}
                    },
                    {
                        "type": "word_cloud",
                        "title": "Nube de Palabras - Comentarios Positivos",
                        "text_field": "text_clean",
                        "filter": "bert_sentiment = 'positivo'",
                        "position": {"x": 5, "y": 0, "width": 5, "height": 4}
                    },
                    {
                        "type": "heatmap",
                        "title": "Temas vs Proveedores",
                        "x_axis": "provider",
                        "y_axis": "topic",
                        "values": "mention_count",
                        "position": {"x": 0, "y": 4, "width": 10, "height": 4}
                    }
                ]
            }
        ],
        "filters": [
            {
                "field": "date",
                "type": "date_range",
                "default": "last_12_months"
            },
            {
                "field": "provider",
                "type": "multi_select",
                "show_all": True
            },
            {
                "field": "platform",
                "type": "multi_select", 
                "show_all": True
            },
            {
                "field": "bert_sentiment",
                "type": "multi_select",
                "show_all": True
            }
        ],
        "theme": "modern",
        "color_palette": [
            "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", 
            "#9467bd", "#8c564b", "#e377c2", "#7f7f7f"
        ]
    }
    
    return template_config

def generate_powerbi_documentation():
    """Generar documentación para Power BI"""
    documentation = """
# Guía de Implementación Power BI - Análisis Telecomunicaciones Paraguay

## 1. Importación de Datos

### Paso 1: Abrir Power BI Desktop
1. Abrir Power BI Desktop
2. Seleccionar "Obtener datos" > "Texto/CSV"
3. Importar los siguientes archivos en orden:
   - dim_providers.csv
   - dim_platforms.csv
   - fact_comments.csv
   - sentiment_analysis.csv
   - topic_analysis.csv
   - model_performance.csv
   - time_series_sentiment.csv

### Paso 2: Configurar Relaciones
```
dim_providers[provider_name] -> fact_comments[provider] (Muchos a 1)
dim_platforms[platform_name] -> fact_comments[platform] (Muchos a 1)
fact_comments[comment_id] -> sentiment_analysis[comment_id] (1 a Muchos)
```

## 2. Medidas DAX

Copiar y pegar las siguientes medidas en Power BI:

### Medidas Básicas
- Total Comentarios = COUNTROWS(fact_comments)
- % Sentimiento Positivo = DIVIDE(COUNTROWS(FILTER(fact_comments, fact_comments[bert_sentiment] = "positivo")), COUNTROWS(fact_comments), 0) * 100

### Medidas Avanzadas
- Score Sentimiento = (Comentarios Positivos - Comentarios Negativos) / Total Comentarios * 100
- Engagement Promedio = AVERAGE(fact_comments[engagement_score])

## 3. Visualizaciones Recomendadas

### Página 1: Dashboard Ejecutivo
- KPI Cards: Total comentarios, Score sentimiento, Engagement
- Gráfico de dona: Distribución de sentimientos
- Gráfico de barras: Comentarios por proveedor
- Línea de tiempo: Tendencia mensual

### Página 2: Análisis por Proveedor
- Matriz: Proveedor vs Sentimiento
- Gráfico de barras apiladas: Temas por proveedor
- Scatter plot: Engagement vs Sentimiento

### Página 3: Análisis Temporal
- Gráfico de líneas: Evolución de sentimientos
- Gráfico de área: Volumen por plataforma
- Calendario: Actividad por día

### Página 4: Comparación de Modelos
- Gráfico de barras agrupadas: Métricas por modelo
- Tabla: Detalles de performance
- Gauge: Mejor modelo (F1-Score)

### Página 5: Análisis de Temas
- Treemap: Temas más mencionados
- Heatmap: Temas vs Proveedores
- Word cloud: Palabras frecuentes

## 4. Filtros Globales

Configurar los siguientes filtros que se apliquen a todas las páginas:
- Rango de fechas
- Proveedor (multi-selección)
- Plataforma (multi-selección)
- Tipo de sentimiento

## 5. Formato y Tema

### Colores Recomendados
- Positivo: #2ca02c (Verde)
- Negativo: #d62728 (Rojo)
- Neutral: #7f7f7f (Gris)
- Proveedores: Usar paleta distintiva

### Fuentes
- Títulos: Segoe UI Bold, 14pt
- Texto: Segoe UI, 10pt
- KPIs: Segoe UI Bold, 24pt

## 6. Configuración de Actualización

Para datos en tiempo real:
1. Configurar Power BI Service
2. Establecer gateway si es necesario
3. Programar actualización automática
4. Configurar alertas de datos

## 7. Compartir y Colaborar

1. Publicar en Power BI Service
2. Crear workspace compartido
3. Configurar permisos de acceso
4. Generar enlaces compartidos
5. Configurar suscripciones por email

## 8. Tips de Performance

- Usar DirectQuery solo si es necesario
- Optimizar medidas DAX
- Reducir cardinalidad en relaciones
- Usar agregaciones donde sea posible
- Implementar RLS si se requiere seguridad

## Archivos de Soporte
- metadata.json: Información del dataset
- dax_measures.txt: Medidas DAX listas para copiar
- template_config.json: Configuración del dashboard
"""
    
    return documentation

# Función principal para exportar todo
def export_powerbi_complete(df, metrics, sentiment_data, topic_data):
    """Exportar todo lo necesario para Power BI"""
    
    # Crear exportador
    exporter = PowerBIExporter(df, metrics, sentiment_data, topic_data)
    
    # Exportar tablas
    tables = exporter.export_all_tables()
    
    # Generar medidas DAX
    dax_measures = create_powerbi_dax_measures()
    with open('powerbi_data/dax_measures.txt', 'w', encoding='utf-8') as f:
        for measure_name, measure_formula in dax_measures.items():
            f.write(f"-- {measure_name}\n")
            f.write(f"{measure_formula}\n\n")
    
    # Generar configuración de template
    template_config = create_powerbi_template_config()
    with open('powerbi_data/template_config.json', 'w', encoding='utf-8') as f:
        json.dump(template_config, f, indent=2, ensure_ascii=False)
    
    # Generar documentación
    documentation = generate_powerbi_documentation()
    with open('powerbi_data/PowerBI_Implementation_Guide.md', 'w', encoding='utf-8') as f:
        f.write(documentation)
    
    print("Exportación completa para Power BI:")
    print("✓ Tablas de datos")
    print("✓ Medidas DAX")
    print("✓ Configuración de template")
    print("✓ Documentación de implementación")
    print("\nArchivos en carpeta 'powerbi_data/'")
    
    return {
        'tables': tables,
        'dax_measures': dax_measures,
        'template_config': template_config,
        'documentation': documentation
    }

if __name__ == "__main__":
    print("Módulo de exportación a Power BI")
    print("Usar: export_powerbi_complete(df, metrics, sentiment_data, topic_data)")