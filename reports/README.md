# Informes, resultados y evidencias

Esta carpeta contiene los resultados del análisis del modelo de detección de transacciones fraudulentas y las evidencias de implementación y despliegue de la API.

## 1. Resultados del modelo y monitorización

- `importancia_variables.png`: gráfico de importancia de las variables del modelo XGBoost.
- `metricas_produccion.csv`: métricas de evaluación de los modelos en el periodo de producción.
- `data_drift_wasserstein.csv`: comparación de las distribuciones de variables numéricas entre los periodos de referencia y producción.
- `prevalencia_fraude.csv`: comparación de la prevalencia del fraude entre ambos periodos.
- `informe_monitorizacion.html`: informe de evaluación y monitorización retrospectiva.
- `evidencia_mlflow_monitorizacion.png`: evidencia de experimentos y resultados registrados en MLflow.
- `flujo_trabajo.png`: representación del flujo de trabajo del proyecto.

## 2. Evidencias de la API y despliegue

- `evidencia_api_health.png`: verificación del estado de salud de la API.
- `evidencia_api_swagger.png`: documentación interactiva de los endpoints mediante Swagger UI.
- `evidencia_api_predict.png`: prueba del endpoint de predicción.
- `evidencia_prediccion_produccion.png`: evidencia de una predicción realizada en el entorno productivo.
- `render_metrics.png`: evidencia de las métricas expuestas por la API para su integración con Prometheus.

## Finalidad

Estos archivos permiten documentar el rendimiento del modelo, la monitorización de datos, los experimentos de MLflow y las pruebas de funcionamiento y despliegue de la API.
