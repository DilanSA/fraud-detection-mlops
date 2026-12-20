# Monitorización de la aplicación

Esta carpeta contiene los archivos de configuración para implementar la monitorización de la API de detección de fraude.

## Componentes

- **FastAPI:** expone métricas mediante el endpoint `/metrics`.
- **Prometheus:** configuración para recopilar métricas de la API.
- **Alertas:** reglas para detectar indisponibilidad y latencia elevada.
- **Grafana:** definición de un dashboard para visualizar las métricas.

## Archivos

- `prometheus.yml`: configuración de recopilación de métricas.
- `alerts.yml`: reglas de alertas.
- `grafana-dashboard.json`: definición del dashboard de monitorización.

## Métricas disponibles

- `api_requests_total`: número de solicitudes recibidas.
- `api_request_latency_seconds`: distribución de los tiempos de respuesta.

## Estado de implementación

| Componente | Estado |
|---|---|
| Instrumentación FastAPI | Implementado |
| Endpoint `/metrics` | Implementado |
| Configuración Prometheus | Preparada |
| Reglas de alertas | Preparadas |
| Dashboard Grafana | Definido |
| Servidor Prometheus | Pendiente de despliegue |
| Servicio Grafana | Pendiente de despliegue |
