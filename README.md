# Detección de transacciones fraudulentas con Machine Learning

## 1. Descripción del proyecto

Este proyecto desarrolla una solución de Machine Learning para identificar transacciones financieras fraudulentas mediante un modelo de clasificación basado en XGBoost. Se utiliza un conjunto de datos de aproximadamente 6,36 millones de transacciones, con el propósito de entrenar, optimizar y evaluar modelos sobre periodos temporales independientes.

La solución integra un flujo de trabajo de Machine Learning con componentes de ingeniería y despliegue: preprocesamiento, entrenamiento, evaluación, seguimiento de experimentos con MLflow, desarrollo de una API REST con FastAPI, contenerización mediante Docker y despliegue en Render.

Asimismo, se incorporan mecanismos de monitorización retrospectiva del modelo y métricas de funcionamiento de la API mediante Prometheus Client.

## 2. Objetivos

- Desarrollar un modelo de clasificación para detectar transacciones financieras fraudulentas.
- Optimizar los hiperparámetros mediante RandomizedSearchCV.
- Evaluar el rendimiento con métricas apropiadas para conjuntos de datos desbalanceados.
- Interpretar la importancia de las variables predictoras.
- Analizar cambios en la distribución de los datos y en la prevalencia del fraude.
- Registrar experimentos, métricas y artefactos mediante MLflow.
- Implementar una API REST para realizar predicciones sobre nuevas transacciones.
- Contenerizar la aplicación mediante Docker.
- Desplegar el servicio de predicción en una plataforma cloud.
- Exponer métricas de solicitudes y tiempos de respuesta para facilitar la monitorización de la aplicación.

## 3. Fuente de datos

El conjunto de datos se obtuvo de Kaggle:

[Conjunto de datos de transacciones financieras para detección de fraude](https://www.kaggle.com/datasets/charlesbeauchamp/ps-20174392719-1491204439457-logcsv?resource=download)

- **Archivo:** `dataset_proyecto.csv`
- **Registros:** 6.362.620 transacciones.
- **Variables:** 11.
- **Variable objetivo:** `isFraud`.

La variable objetivo identifica si una transacción es fraudulenta. El conjunto presenta un fuerte desbalance entre transacciones legítimas y fraudulentas.

## 4. Problema de Machine Learning

El problema se plantea como una tarea de aprendizaje supervisado de clasificación binaria.

El modelo recibe información de una transacción financiera y estima si corresponde a una operación legítima o fraudulenta.

| Elemento | Descripción |
|---|---|
| Tipo de aprendizaje | Supervisado |
| Tipo de problema | Clasificación binaria |
| Variable objetivo | `isFraud` |
| Clase 0 | Transacción legítima |
| Clase 1 | Transacción fraudulenta |
| Modelo principal | XGBoost |
| Métrica de selección | Average Precision |

## 5. Flujo de trabajo y arquitectura

El proyecto contempla dos flujos relacionados: el desarrollo y evaluación del modelo, y la puesta en funcionamiento del servicio de predicción.

### 5.1. Flujo de Machine Learning

1. Preparación y limpieza de los datos.
2. Separación temporal de los conjuntos de referencia y producción.
3. Preprocesamiento de variables numéricas y categóricas.
4. Entrenamiento del modelo XGBoost original.
5. Optimización de hiperparámetros mediante RandomizedSearchCV.
6. Evaluación y comparación de modelos.
7. Interpretabilidad y análisis de importancia de variables.
8. Monitorización retrospectiva y registro de experimentos con MLflow.

### 5.2. Arquitectura de despliegue

```mermaid
flowchart TD
    A[Cliente / Usuario] --> B[API REST - FastAPI]
    B --> C[Validación de datos - Pydantic]
    C --> D[Preprocesador - Joblib]
    D --> E[Modelo XGBoost]
    E --> F[Predicción y probabilidad de fraude]
    F --> B

    B --> G[Endpoint /metrics]
    G --> H[Métricas compatibles con Prometheus]

    I[Repositorio GitHub] --> J[Render]
    J --> K[Construcción de imagen Docker]
    K --> B

    L[MLflow] --> M[Seguimiento de experimentos y artefactos]
```

La API recibe los datos de una transacción, valida su estructura, aplica el preprocesamiento correspondiente y utiliza el modelo XGBoost para generar una predicción y una probabilidad estimada de fraude.

El despliegue se realiza mediante una imagen Docker construida por Render a partir del repositorio de GitHub.

## 6. Estrategia de evaluación temporal

Los datos se separaron según la variable temporal `step`:

- **Referencia y entrenamiento:** `step <= 400`, con 5.787.030 transacciones.
- **Producción y evaluación:** `step >= 401`, con 575.590 transacciones.

El periodo de producción se mantuvo separado del entrenamiento y de la búsqueda de hiperparámetros para evaluar la capacidad de generalización temporal de los modelos.

## 7. Optimización de hiperparámetros

Se utilizó RandomizedSearchCV con seis configuraciones, validación cruzada estratificada de tres particiones y una muestra de 200.000 transacciones del periodo de entrenamiento.

La métrica utilizada para seleccionar la configuración fue Average Precision.

Los mejores hiperparámetros encontrados fueron:

- `n_estimators`: 150
- `max_depth`: 3
- `learning_rate`: 0.1
- `min_child_weight`: 5
- `subsample`: 1.0
- `colsample_bytree`: 1.0

El modelo optimizado se entrenó posteriormente con el conjunto completo de referencia.

## 8. Resultados de evaluación

Los modelos se evaluaron en el periodo de producción con un umbral de clasificación de 0,5.

| Métrica | XGBoost original | XGBoost optimizado |
|---|---:|---:|
| Average Precision (PR-AUC) | 0,9726 | 0,9516 |
| ROC-AUC | 0,9998 | 0,9996 |
| Precisión de fraude | 0,5714 | 0,2796 |
| Recall de fraude | 0,9971 | 0,9997 |
| Falsas alarmas | 2.794 | 9.621 |
| Fraudes no detectados | 11 | 1 |

El modelo original obtuvo mejores resultados en Average Precision y precisión de fraude, además de generar menos falsas alarmas. El optimizado alcanzó un recall ligeramente superior, a costa de incrementar las falsas alarmas.

Por estos resultados, se conserva el modelo original como modelo principal del proyecto y como modelo utilizado por la API.

## 9. Interpretabilidad

Se analizó la importancia de las variables del modelo XGBoost para identificar cuáles contribuyen más a sus predicciones.

Los resultados se presentan en `reports/importancia_variables.png`.

La importancia del modelo describe su comportamiento predictivo y no debe interpretarse como evidencia de causalidad.

## 10. Monitorización del modelo

Se realizaron análisis retrospectivos para comparar los periodos de referencia y producción:

- Distancia de Wasserstein para comparar las distribuciones de seis variables numéricas.
- Comparación de la prevalencia del fraude entre periodos.
- Evaluación de métricas de clasificación en el periodo de producción.

La prevalencia del fraude aumentó de 0,0774 % en referencia a 0,6491 % en producción. Este cambio constituye una señal que requiere seguimiento, pero no demuestra por sí solo la existencia de concept drift ni un deterioro del modelo.

La monitorización del modelo implementada en esta etapa corresponde a un análisis retrospectivo y no constituye todavía un sistema automatizado de detección de cambios en tiempo real.

## 11. Seguimiento de experimentos con MLflow

Se utilizó MLflow para registrar y consultar los experimentos asociados al desarrollo del sistema de detección de transacciones fraudulentas.

El experimento principal se denomina `deteccion_fraude` e incluye ejecuciones relacionadas con la búsqueda de hiperparámetros, la comparación de modelos, el registro de artefactos y la monitorización.

Los elementos registrados incluyen:

- **Modelo principal:** `xgboost_fraude.joblib`.
- **Preprocesador:** `preprocessor.joblib`.
- **Modelo optimizado:** `xgboost_fraude_optimizado.joblib`.
- **Métricas de evaluación:** Average Precision, ROC-AUC, precisión y recall para fraude, falsas alarmas y fraudes no detectados.
- **Artefactos de monitorización:** `metricas_produccion.csv`, `data_drift_wasserstein.csv`, `prevalencia_fraude.csv` e `informe_monitorizacion.html`.

La evidencia de ejecución se obtuvo mediante la interfaz de MLflow, donde se verificaron los experimentos, sus métricas y los artefactos registrados.

La base de datos de seguimiento de MLflow y sus archivos internos se almacenan localmente y no se incluyen directamente en el repositorio. Por tanto, la interfaz local no constituye un enlace público de consulta.

## 12. API REST para predicción

Se implementó una API REST utilizando FastAPI para permitir la evaluación de nuevas transacciones mediante solicitudes HTTP.

La API utiliza el preprocesador y el modelo XGBoost original almacenados en la carpeta `models/`.

### 12.1. Endpoints disponibles

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Información general de la API. |
| GET | `/health` | Verificación del estado del servicio. |
| POST | `/predict` | Predicción de una transacción financiera. |
| GET | `/metrics` | Exposición de métricas de funcionamiento de la API. |
| GET | `/docs` | Documentación interactiva de la API mediante Swagger UI. |

### 12.2. Diccionario de variables de entrada

El endpoint `/predict` recibe siete variables predictoras:

| Variable | Tipo | Descripción |
|---|---|---|
| `step` | Integer | Unidad temporal de la transacción. |
| `type` | String | Tipo de transacción: CASH_IN, CASH_OUT, DEBIT, PAYMENT o TRANSFER. |
| `amount` | Float | Importe de la transacción. |
| `oldbalanceOrg` | Float | Saldo de la cuenta de origen antes de la transacción. |
| `newbalanceOrig` | Float | Saldo de la cuenta de origen después de la transacción. |
| `oldbalanceDest` | Float | Saldo de la cuenta de destino antes de la transacción. |
| `newbalanceDest` | Float | Saldo de la cuenta de destino después de la transacción. |

Las variables categóricas y numéricas son validadas mediante Pydantic antes de aplicar el preprocesamiento.

### 12.3. Ejemplo de solicitud

```json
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

### 12.4. Ejemplo de respuesta

```json
{
  "prediction": 0,
  "classification": "Legitimate",
  "fraud_probability": 0.000977
}
```

La respuesta contiene:

- `prediction`: clase predicha (0 = legítima; 1 = fraudulenta).
- `classification`: descripción de la clasificación.
- `fraud_probability`: probabilidad estimada de que la transacción sea fraudulenta.

El ejemplo corresponde a una prueba técnica con datos sintéticos y no representa una evaluación general del rendimiento del modelo.

### 12.5. Acceso a la API desplegada

**URL del servicio:**

https://fraud-detection-mlops-d5e2.onrender.com

**Documentación interactiva:**

https://fraud-detection-mlops-d5e2.onrender.com/docs

**Verificación del servicio:**

https://fraud-detection-mlops-d5e2.onrender.com/health

**Métricas de la aplicación:**

https://fraud-detection-mlops-d5e2.onrender.com/metrics

## 13. Monitorización de la aplicación con Prometheus

Se incorporó instrumentación de métricas mediante la biblioteca `prometheus-client`, integrada en la API desarrollada con FastAPI.

El endpoint `/metrics` expone las métricas en un formato compatible con Prometheus, permitiendo consultar información sobre el comportamiento y la actividad del servicio.

### Métricas implementadas

| Métrica | Tipo | Descripción |
|---|---|---|
| `api_requests_total` | Counter | Número acumulado de solicitudes recibidas, clasificadas por método HTTP, endpoint y código de estado. |
| `api_request_latency_seconds` | Histogram | Distribución de los tiempos de respuesta de los endpoints. |

También se exponen métricas estándar del entorno Python, como información de la plataforma y estadísticas del recolector de basura.

### Funcionamiento

1. El cliente realiza una solicitud a la API.
2. El middleware registra el método HTTP, endpoint y código de respuesta.
3. Se mide el tiempo de procesamiento de la solicitud.
4. Los valores se actualizan en los contadores e histogramas.
5. El endpoint `/metrics` permite consultar las métricas acumuladas.

La instrumentación permite disponer de información sobre el volumen de solicitudes y los tiempos de respuesta de la aplicación.

**Alcance actual:** las métricas están expuestas desde la API. No se ha configurado un servidor Prometheus externo para su recolección periódica ni un dashboard de visualización en Grafana.

## 14. Contenerización y despliegue

### 14.1. Docker

Se desarrolló un `Dockerfile` para empaquetar la API, sus dependencias y los archivos necesarios para realizar predicciones.

La imagen utiliza Python 3.11 e instala las dependencias definidas en `requirements-api.txt`.

Los componentes incluidos en la imagen son:

- Código de la API (`app/api.py`).
- Preprocesador (`models/preprocessor.joblib`).
- Modelo XGBoost principal (`models/xgboost_fraude.joblib`).
- Dependencias para la ejecución del servicio.

El contenedor expone el puerto 8000 y ejecuta la aplicación mediante Uvicorn.

### 14.2. Despliegue en Render

El servicio se desplegó en Render como una aplicación web utilizando el runtime Docker.

El flujo de despliegue es el siguiente:

1. Los archivos del proyecto se almacenan en GitHub.
2. Render se conecta al repositorio y a la rama principal `main`.
3. Ante una actualización detectada en el repositorio, se inicia un nuevo despliegue automático.
4. Render construye la imagen Docker a partir del `Dockerfile`.
5. Se instala el entorno de ejecución y se inicia FastAPI mediante Uvicorn.
6. La API queda disponible mediante una URL pública.

**Plataforma:** Render.

**Runtime:** Docker.

**Repositorio:** https://github.com/DilanSA/fraud-detection-mlops

**Servicio desplegado:** https://fraud-detection-mlops-d5e2.onrender.com

El despliegue fue validado mediante los endpoints `/health`, `/docs`, `/predict` y `/metrics`.

### 14.3. Integración y despliegue continuo

Se utiliza la integración de GitHub con Render para detectar cambios en la rama principal y activar nuevos despliegues de la aplicación.

Este mecanismo automatiza la construcción y publicación de nuevas versiones del servicio.

No se ha implementado todavía una canalización independiente de integración continua con pruebas automatizadas mediante GitHub Actions o Jenkins.

## 15. Control de versiones

Se utilizó GitHub para gestionar las versiones del proyecto y organizar la integración de cambios.

- **`main`:** rama principal que contiene la versión estable del proyecto.
- **`development`:** rama de trabajo para incorporar y revisar modificaciones antes de integrarlas en la rama principal.
- **Pull Requests:** se utilizaron para integrar cambios entre ramas y mantener un historial de las modificaciones.
- **Versión `v1.0.0`:** se publicó una versión inicial del proyecto mediante una release de GitHub.

La integración de cambios se realizó mediante Pull Requests entre `main` y `development`, con el objetivo de mantener trazabilidad y separar el desarrollo de la versión estable.

## 16. Estructura del repositorio

```text
fraud-detection-mlops/
│
├── app/
│   ├── api.py
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
│
├── models/
│   ├── preprocessor.joblib
│   ├── xgboost_fraude.joblib
│   ├── xgboost_fraude_optimizado.joblib
│   └── README.md
│
├── notebooks/
│   └── Notebooks de análisis y entrenamiento
│
├── reports/
│   ├── flujo_trabajo.png
│   ├── importancia_variables.png
│   ├── metricas_produccion.csv
│   ├── data_drift_wasserstein.csv
│   ├── prevalencia_fraude.csv
│   ├── informe_monitorizacion.html
│   └── Evidencias de ejecución y despliegue
│
├── data/
│   └── Documentación y acceso al conjunto de datos
│
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── requirements-api.txt
├── .gitignore
└── README.md
```

Los archivos de datos originales y los archivos temporales del entorno de desarrollo no se incluyen en la imagen de despliegue.

## 17. Tecnologías utilizadas

| Componente | Tecnología | Función |
|---|---|---|
| Lenguaje | Python 3.11 | Desarrollo de la solución. |
| Procesamiento de datos | pandas, Polars, NumPy | Preparación y transformación de datos. |
| Machine Learning | scikit-learn, XGBoost | Entrenamiento, optimización y predicción. |
| Análisis estadístico | SciPy | Comparación de distribuciones. |
| Visualización | Matplotlib | Gráficos y análisis exploratorio. |
| Seguimiento de experimentos | MLflow | Registro de experimentos y artefactos. |
| Serialización | Joblib | Almacenamiento y carga de modelos. |
| API REST | FastAPI | Servicio de predicción. |
| Servidor ASGI | Uvicorn | Ejecución de la API. |
| Validación | Pydantic | Validación de los datos de entrada. |
| Métricas | Prometheus Client | Instrumentación y exposición de métricas. |
| Contenerización | Docker | Empaquetado de la aplicación. |
| Control de versiones | Git y GitHub | Gestión del código fuente. |
| Despliegue cloud | Render | Publicación del servicio. |

## 18. Limitaciones y trabajo futuro

A pesar de que se implementó un flujo funcional de predicción y despliegue, se identifican oportunidades de mejora:

- Incorporar una evaluación del modelo sobre múltiples periodos temporales.
- Evaluar y ajustar el umbral de clasificación según los costos operativos de las falsas alarmas y los fraudes no detectados.
- Automatizar la detección de cambios en la distribución de los datos.
- Configurar un servidor Prometheus para la recolección periódica de métricas.
- Implementar dashboards de monitorización con Grafana.
- Incorporar pruebas automatizadas y una canalización CI/CD independiente.
- Publicar los experimentos de MLflow en un entorno accesible externamente.
- Evaluar estrategias de actualización y versionado de modelos.

## 19. Conclusiones

El proyecto permitió desarrollar una solución de detección de transacciones fraudulentas basada en XGBoost, evaluada mediante una estrategia de separación temporal que permitió comparar el comportamiento de los modelos sobre un periodo independiente.

El modelo XGBoost original fue seleccionado como modelo principal debido a su mejor Average Precision y menor cantidad de falsas alarmas frente al modelo optimizado.

Además del desarrollo del modelo, se implementó una API REST con FastAPI que permite recibir transacciones, validar sus variables de entrada y generar predicciones. La aplicación fue contenerizada mediante Docker y desplegada en Render, donde se verificó el funcionamiento de sus principales endpoints.

Finalmente, se incorporó instrumentación con Prometheus Client para exponer métricas de solicitudes y tiempos de respuesta, complementando los análisis retrospectivos de monitorización del modelo.

En conjunto, el proyecto integra componentes de Machine Learning Engineering que abarcan el desarrollo, evaluación, trazabilidad, puesta en producción y observabilidad inicial de una solución de detección de fraude.

---

**Autor:** Dilan Suárez Agüero

**Repositorio:** https://github.com/DilanSA/fraud-detection-mlops

**API desplegada:** https://fraud-detection-mlops-d5e2.onrender.com
