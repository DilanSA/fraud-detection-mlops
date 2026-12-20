# Detección de transacciones fraudulentas con Machine Learning y MLOps

## 1. Descripción del proyecto

Este proyecto desarrolla una solución de Machine Learning para
identificar transacciones financieras fraudulentas mediante
clasificación supervisada con XGBoost. Se inició durante el Curso III y
se amplió durante el Curso IV de Machine Learning Engineering con
componentes de MLOps.

La solución integra preprocesamiento, entrenamiento, optimización,
evaluación temporal, interpretabilidad, seguimiento con MLflow,
monitorización retrospectiva, API con FastAPI, Docker, despliegue en
Render y exposición de métricas mediante Prometheus.

## 2. Objetivos

-   Detectar transacciones financieras fraudulentas mediante
    clasificación.
-   Optimizar hiperparámetros con RandomizedSearchCV.
-   Evaluar el modelo con métricas apropiadas para clases
    desbalanceadas.
-   Analizar la importancia de las variables.
-   Comparar distribuciones y prevalencia de fraude.
-   Registrar experimentos y artefactos con MLflow.
-   Desarrollar y desplegar una API de inferencia.
-   Instrumentar métricas de aplicación.

## 3. Fuente de datos

Fuente: [Kaggle -
PaySim](https://www.kaggle.com/datasets/charlesbeauchamp/ps-20174392719-1491204439457-logcsv?resource=download)

-   Archivo: `dataset_proyecto.csv`
-   Registros: 6.362.620 transacciones.
-   Variables: 11.
-   Variable objetivo: `isFraud`.

El conjunto presenta un fuerte desbalance entre transacciones legítimas
y fraudulentas.

## 4. Flujo de trabajo

![Flujo de trabajo del proyecto](reports/flujo_trabajo.png)

### 4.1. Desarrollo del modelo

1.  Preprocesamiento y transformación de variables.
2.  Entrenamiento del modelo original y optimización de hiperparámetros.
3.  Evaluación temporal de los modelos.
4.  Interpretabilidad mediante importancia de variables.
5.  Monitorización retrospectiva de distribuciones y prevalencia.
6.  Registro de experimentos y artefactos con MLflow.

### 4.2. Despliegue

1.  Selección del modelo y preprocesador.
2.  Desarrollo de API con FastAPI y validación con Pydantic.
3.  Instrumentación de métricas con Prometheus Client.
4.  Construcción de imagen Docker.
5.  Despliegue en Render.
6.  Validación de endpoints.

## 5. Estrategia de evaluación temporal

Los datos se separaron según `step`:

-   **Referencia y entrenamiento:** `step <= 400`, 5.787.030
    transacciones.
-   **Producción y evaluación:** `step >= 401`, 575.590 transacciones.

El periodo de producción se mantuvo separado del entrenamiento y de la
búsqueda de hiperparámetros para evaluar la generalización temporal.

## 6. Optimización de hiperparámetros

Se utilizó RandomizedSearchCV con seis configuraciones, validación
cruzada estratificada de tres particiones y una muestra de 200.000
transacciones del periodo de entrenamiento. La métrica de selección fue
Average Precision.

Mejores hiperparámetros:

-   `n_estimators`: 150
-   `max_depth`: 3
-   `learning_rate`: 0.1
-   `min_child_weight`: 5
-   `subsample`: 1.0
-   `colsample_bytree`: 1.0

El modelo optimizado se entrenó posteriormente con el conjunto completo
de referencia.

## 7. Resultados de evaluación

Evaluación en el periodo de producción con umbral de clasificación de
0,5.

  Métrica                        XGBoost original   XGBoost optimizado
  ---------------------------- ------------------ --------------------
  Average Precision (PR-AUC)               0,9726               0,9516
  ROC-AUC                                  0,9998               0,9996
  Precisión de fraude                      0,5714               0,2796
  Recall de fraude                         0,9971               0,9997
  Falsas alarmas                            2.794                9.621
  Fraudes no detectados                        11                    1

El modelo original obtuvo mejor Average Precision y precisión de fraude,
además de menos falsas alarmas. El optimizado alcanzó un recall
ligeramente superior, a costa de incrementar las falsas alarmas. Por
ello, se conserva el modelo original como principal.

## 8. Interpretabilidad

Se analizó la importancia de las variables del modelo XGBoost. Los
resultados se presentan en `reports/importancia_variables.png`.

La importancia describe el comportamiento predictivo y no debe
interpretarse como evidencia de causalidad.

## 9. Monitorización retrospectiva

Se realizaron análisis retrospectivos:

-   Distancia de Wasserstein para comparar las distribuciones de seis
    variables numéricas.
-   Comparación de prevalencia del fraude.
-   Evaluación de métricas de clasificación en producción.

La prevalencia aumentó de 0,0774 % en referencia a 0,6491 % en
producción. Este cambio requiere seguimiento, pero no demuestra por sí
solo concept drift ni deterioro del modelo.

La monitorización corresponde a un análisis retrospectivo; no es un
sistema automatizado de monitorización en tiempo real.

## 10. Seguimiento de experimentos con MLflow

Se utilizó MLflow para registrar experimentos del proyecto. El
experimento principal se denomina `deteccion_fraude`.

Elementos registrados:

-   Modelo principal: `xgboost_fraude.joblib`.
-   Preprocesador: `preprocessor.joblib`.
-   Modelo optimizado: `xgboost_fraude_optimizado.joblib`.
-   Métricas: Average Precision, ROC-AUC, precisión, recall, falsas
    alarmas y fraudes no detectados.
-   Artefactos: `metricas_produccion.csv`, `data_drift_wasserstein.csv`,
    `prevalencia_fraude.csv` e `informe_monitorizacion.html`.

MLflow se ejecuta localmente y no cuenta con una interfaz pública de
consulta. La evidencia visual se encuentra en
`reports/evidencia_mflow_monitorizacion.png`.

## 11. API de inferencia con FastAPI

Se desarrolló una API REST para realizar predicciones sobre nuevas
transacciones. La API utiliza `xgboost_fraude.joblib` y
`preprocessor.joblib`, conservando la secuencia de transformación del
entrenamiento.

### 11.1. Flujo de inferencia

1.  Recepción de la solicitud HTTP.
2.  Validación de datos mediante Pydantic.
3.  Conversión a DataFrame de pandas.
4.  Transformación con el preprocesador.
5.  Predicción mediante XGBoost.
6.  Cálculo de probabilidad de fraude.
7.  Respuesta JSON.

### 11.2. Variables de entrada

La API requiere siete variables:

  -----------------------------------------------------------------------
  Variable                Tipo                    Descripción
  ----------------------- ----------------------- -----------------------
  `step`                  Integer                 Unidad temporal de la
                                                  transacción.

  `type`                  String                  CASH_IN, CASH_OUT,
                                                  DEBIT, PAYMENT o
                                                  TRANSFER.

  `amount`                Float                   Importe de la
                                                  transacción.

  `oldbalanceOrg`         Float                   Saldo de origen antes
                                                  de la transacción.

  `newbalanceOrig`        Float                   Saldo de origen después
                                                  de la transacción.

  `oldbalanceDest`        Float                   Saldo de destino antes
                                                  de la transacción.

  `newbalanceDest`        Float                   Saldo de destino
                                                  después de la
                                                  transacción.
  -----------------------------------------------------------------------

Los valores numéricos deben ser no negativos y `type` debe corresponder
a una categoría admitida.

### 11.3. Endpoints

  Método   Endpoint     Descripción
  -------- ------------ ---------------------------------------
  GET      `/`          Información general de la API.
  GET      `/health`    Estado del servicio.
  POST     `/predict`   Predicción de una transacción.
  GET      `/metrics`   Métricas en formato Prometheus.
  GET      `/docs`      Documentación interactiva Swagger UI.

### 11.4. Ejemplo de solicitud

``` json
{
  "step": 401,
  "type": "TRANSFER",
  "amount": 1000,
  "oldbalanceOrg": 5000,
  "newbalanceOrig": 4000,
  "oldbalanceDest": 10000,
  "newbalanceDest": 11000
}
```

### 11.5. Ejemplo de respuesta

``` json
{
  "prediction": 0,
  "classification": "Legitimate",
  "fraud_probability": 0.000977
}
```

La respuesta incluye la clasificación y la probabilidad estimada de
fraude. El ejemplo corresponde a una prueba técnica con una transacción
sintética, no a una evaluación general del modelo en producción.

## 12. Métricas de aplicación con Prometheus

Se incorporó `prometheus-client` para exponer métricas de solicitudes y
latencia mediante `/metrics`.

  -------------------------------------------------------------------------------
  Métrica                         Tipo                    Descripción
  ------------------------------- ----------------------- -----------------------
  `api_requests_total`            Counter                 Total de solicitudes
                                                          por endpoint, método y
                                                          código de respuesta.

  `api_request_latency_seconds`   Histogram               Distribución del tiempo
                                                          de respuesta.
  -------------------------------------------------------------------------------

También se exponen métricas generales del entorno de ejecución de
Python.

**Alcance:** se implementó la instrumentación y el endpoint de
exposición. No se ha desplegado un servidor Prometheus que realice
scraping ni un dashboard de Grafana.

## 13. Contenerización y despliegue

### 13.1. Docker

Se creó un `Dockerfile` basado en `python:3.11-slim`. La imagen incluye
las dependencias de `requirements-api.txt`, el código de FastAPI, el
preprocesador y el modelo principal.

El contenedor utiliza Uvicorn y la variable de entorno `PORT` para
adaptarse al puerto asignado por la plataforma.

Se incorporó `.dockerignore` para excluir entornos virtuales, notebooks,
datos y archivos innecesarios.

### 13.2. Despliegue en Render

La API se desplegó en Render como servicio web conectado al repositorio
de GitHub. Render construye la imagen Docker a partir del `Dockerfile`
de la raíz del repositorio.

**Servicio desplegado:**

[Fraud Detection API](https://fraud-detection-mlops-d5e2.onrender.com)

Se habilitó el despliegue automático asociado a los cambios de la rama
`main`.

### 13.3. Validación

Se realizaron las siguientes pruebas:

-   `/health`: respondió con el estado `healthy`.
-   `/docs`: documentación Swagger disponible.
-   `/predict`: solicitud POST con respuesta HTTP 200 y predicción
    válida.
-   `/metrics`: exposición de métricas de solicitudes y latencia.

Enlaces:

-   [API desplegada](https://fraud-detection-mlops-d5e2.onrender.com)
-   [Documentación
    Swagger](https://fraud-detection-mlops-d5e2.onrender.com/docs)
-   [Métricas
    Prometheus](https://fraud-detection-mlops-d5e2.onrender.com/metrics)

La instancia gratuita de Render puede entrar en estado de inactividad
cuando no recibe solicitudes. La primera petición después de un periodo
sin actividad puede presentar una demora adicional.

## 14. Control de versiones y despliegue continuo

Se utilizó GitHub para gestionar las versiones del proyecto:

-   `main`: rama principal con la versión estable.
-   `development`: rama de trabajo.
-   Pull Requests: integración y revisión de cambios.
-   `v1.0.0`: versión inicial publicada mediante una release de GitHub.

Durante el Curso IV se incorporaron los archivos y componentes de
despliegue sin reemplazar el desarrollo previo.

La conexión entre GitHub y Render permite activar una nueva construcción
y despliegue al incorporar cambios a la rama configurada. Este mecanismo
proporciona un flujo básico de despliegue continuo.

No se cuenta todavía con un pipeline independiente de integración
continua que ejecute pruebas automatizadas antes del despliegue.

## 15. Estructura del repositorio

``` text
fraud-detection-mlops/
│
├── app/
│   ├── api.py
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
│
├── data/
│   └── README.md
│
├── models/
│   ├── preprocessor.joblib
│   ├── xgboost_fraude.joblib
│   ├── xgboost_fraude_optimizado.joblib
│   └── README.md
│
├── notebooks/
│   └── Notebooks de análisis, entrenamiento y monitorización
│
├── reports/
│   ├── flujo_trabajo.png
│   ├── importancia_variables.png
│   ├── metricas_produccion.csv
│   ├── data_drift_wasserstein.csv
│   ├── prevalencia_fraude.csv
│   ├── informe_monitorizacion.html
│   └── evidencia_mflow_monitorizacion.png
│
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
├── requirements-api.txt
└── README.md
```

Los modelos utilizados por la API se encuentran en `models/`, mientras
que el código de inferencia está en `app/api.py`. El dashboard de
Streamlit se conserva en `app/app.py` y permite consultar los resultados
de la monitorización retrospectiva.

## 16. Requisitos y reproducibilidad

Para reproducir los análisis se requiere Python y las bibliotecas
indicadas en `requirements.txt`.

Descarga el conjunto de datos desde Kaggle y coloca
`dataset_proyecto.csv` en el directorio correspondiente. Los notebooks
deben ejecutarse siguiendo el orden numérico indicado en sus nombres.

Para ejecutar la API localmente se requiere Python 3.11.

### Instalación de dependencias

``` bash
pip install -r requirements-api.txt
```

### Ejecución local

``` bash
uvicorn app.api:app --reload
```

La API estará disponible en `http://127.0.0.1:8000` y la documentación
en `http://127.0.0.1:8000/docs`.

### Construcción y ejecución con Docker

``` bash
docker build -t fraud-detection-api .
docker run -p 8000:8000 fraud-detection-api
```

## 17. Limitaciones y trabajo futuro

-   La evaluación se realizó sobre un único periodo temporal de
    producción.
-   La optimización se realizó sobre una muestra del conjunto de
    entrenamiento.
-   El umbral de clasificación se fijó en 0,5.
-   Los análisis de distribución no constituyen por sí solos una
    detección concluyente de concept drift.
-   La monitorización del modelo es retrospectiva y no está automatizada
    en tiempo real.
-   MLflow se ejecuta localmente y no cuenta con una interfaz pública.
-   Prometheus está incorporado mediante la exposición de métricas, pero
    no se ha desplegado un servidor de scraping ni un dashboard de
    Grafana.
-   No se ha implementado un pipeline automatizado de CI/CD con Jenkins
    o Azure DevOps.
-   No se ha configurado la publicación de imágenes en DockerHub.
-   La instancia gratuita de Render puede experimentar demoras después
    de periodos de inactividad.

Como siguientes mejoras se plantea:

-   Publicar los experimentos y artefactos de MLflow en un entorno
    accesible externamente.
-   Incorporar un servidor Prometheus para recopilar las métricas de la
    API.
-   Implementar dashboards de Grafana.
-   Automatizar pruebas de integración y validación del modelo.
-   Incorporar un pipeline CI/CD con pruebas antes del despliegue.
-   Implementar mecanismos automatizados para evaluar cambios en los
    datos y el rendimiento del modelo.

## 18. Tecnologías utilizadas

  Categoría                     Tecnologías
  ----------------------------- ------------------------------
  Lenguaje                      Python 3.11
  Análisis y procesamiento      pandas, Polars, NumPy, SciPy
  Machine Learning              scikit-learn, XGBoost
  Visualización                 Matplotlib, Streamlit
  Seguimiento de experimentos   MLflow
  Serialización de modelos      Joblib
  API REST                      FastAPI, Pydantic, Uvicorn
  Métricas de aplicación        Prometheus Client
  Contenerización               Docker
  Despliegue                    Render
  Control de versiones          Git, GitHub

## 19. Conclusiones

El proyecto permitió desarrollar un modelo de Machine Learning para la
detección de transacciones fraudulentas, evaluando su capacidad de
generalización mediante una separación temporal entre los datos de
referencia y producción.

La comparación de modelos permitió identificar que XGBoost original
ofrecía un mejor equilibrio entre Average Precision, precisión de fraude
y falsas alarmas, por lo que se mantuvo como modelo principal.

La incorporación de MLflow permitió registrar los experimentos, métricas
y artefactos asociados al desarrollo del modelo, mientras que los
análisis retrospectivos facilitaron la identificación de cambios en las
distribuciones de los datos y en la prevalencia del fraude.

Como ampliación del proyecto, se desarrolló una API REST con FastAPI
para realizar predicciones sobre nuevas transacciones. La aplicación fue
contenerizada mediante Docker y desplegada en Render, donde se verificó
su disponibilidad y funcionamiento.

Finalmente, se incorporó instrumentación con Prometheus Client para
exponer métricas relacionadas con las solicitudes y los tiempos de
respuesta de la API, estableciendo una base para futuras mejoras de
observabilidad y monitorización.

En conjunto, el proyecto integra el desarrollo de modelos predictivos
con componentes de ingeniería de software y despliegue, avanzando desde
un flujo experimental de Machine Learning hacia una solución de
inferencia accesible mediante una API.

------------------------------------------------------------------------

**Repositorio:** [GitHub -
fraud-detection-mlops](https://github.com/DilanSA/fraud-detection-mlops)

**API desplegada:** [Fraud Detection
API](https://fraud-detection-mlops-d5e2.onrender.com)

**Documentación de la API:** [Swagger
UI](https://fraud-detection-mlops-d5e2.onrender.com/docs)

**Métricas de la API:** [Prometheus
Metrics](https://fraud-detection-mlops-d5e2.onrender.com/metrics)
