# Monitorización de la aplicación

Esta carpeta contiene la configuración y documentación de la monitorización del sistema de detección de fraude.

## Componentes

### API FastAPI
Expone métricas de rendimiento y solicitudes mediante el endpoint `/metrics`.

### Prometheus
La API expone métricas compatibles con Prometheus. Actualmente no se ha desplegado un servidor Prometheus para realizar la recopilación periódica.

### Grafana
Se contempla como herramienta para visualizar las métricas recopiladas por Prometheus. Su integración está pendiente.

## Métricas disponibles

- `api_requests_total`: número total de solicitudes recibidas por la API.
- `api_request_latency_seconds`: distribución del tiempo de respuesta de las solicitudes.

## Estado de implementación

| Componente | Estado |
|---|---|
| Instrumentación FastAPI | Implementado |
| Endpoint `/metrics` | Implementado |
| Servidor Prometheus | Pendiente |
| Dashboards Grafana | Pendiente |
