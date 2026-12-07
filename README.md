# Containerized Application Monitoring System

A containerized Python Flask application monitored using **Prometheus** and **Grafana**. This project demonstrates application observability through metrics collection, dashboard visualization, health checks, and automated alerting.

## Overview

This project implements a small web application and a monitoring stack designed to demonstrate how Site Reliability Engineering (SRE) teams monitor application health, performance, and availability.

The Flask application exposes application endpoints and Prometheus metrics. Prometheus periodically scrapes these metrics, while Grafana provides dashboards for monitoring application performance and health.

Prometheus also evaluates alert rules to detect application outages and elevated HTTP server error rates.

## Architecture

The system consists of three containerized services:

| Component | Purpose |
|---|---|
| Flask | Serves the application and exposes application metrics |
| Prometheus | Collects metrics and evaluates alert rules |
| Grafana | Visualizes metrics through monitoring dashboards |
| Docker Compose | Builds, runs, and manages the services |

### Architecture Diagram

```text
              User / Browser
                    |
                    v
             Flask Application
                Port 5000
                    |
             /      |       \
            /       |        \
       /health   /api/orders  /metrics
                                 |
                                 v
                            Prometheus
                             Port 9090
                                 |
                         Metrics & Alerts
                                 |
                                 v
                              Grafana
                             Port 3000
                                 |
                          Monitoring Dashboard
```

## Technologies Used

- **Python** – Application development and metric instrumentation.
- **Flask** – Lightweight web application framework.
- **Docker** – Containerization of the application and monitoring services.
- **Docker Compose** – Multi-container orchestration.
- **Prometheus** – Metrics collection, querying, and alert evaluation.
- **Grafana** – Monitoring dashboards and metric visualization.
- **PromQL** – Query language used to analyze application metrics.

## Project Structure

```text
application-monitoring-system/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── prometheus/
│   ├── prometheus.yml
│   └── alert_rules.yml
│
├── grafana/
│   └── provisioning/
│       └── datasources/
│           └── datasource.yml
│
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Features

### 1. Containerized Application

The Flask application is packaged into a Docker image and deployed alongside Prometheus and Grafana using Docker Compose.

Each service runs in its own container and communicates through the Docker Compose network.

### 2. Application Health Monitoring

The application provides a `/health` endpoint that returns an HTTP 200 response when the application is operational.

Docker Compose uses this endpoint as a container health check.

### 3. Prometheus Metrics Collection

The application uses the Prometheus Python client to expose metrics through the `/metrics` endpoint.

Metrics include:

- `http_requests_total` – Total HTTP requests, categorized by method, endpoint, and status code.
- `http_request_duration_seconds` – Histogram measuring HTTP request processing time.

Prometheus scrapes the Flask application every five seconds.

### 4. Grafana Dashboards

Grafana connects to Prometheus as its data source and displays application metrics through a dashboard.

The dashboard includes:

- Total HTTP requests.
- HTTP request rate.
- HTTP server errors.
- Application availability.
- 95th percentile (p95) response latency for the slow endpoint.

### 5. Automated Alerting

Prometheus evaluates two alert rules:

**ApplicationDown**

Detects when Prometheus can no longer scrape the Flask application successfully.

- Expression: `up{job="flask-app"} == 0`
- Evaluation duration: 15 seconds
- Severity: Critical

**HighServerErrorRate**

Detects when the proportion of HTTP 5xx responses exceeds 5%.

- Threshold: Greater than 5%.
- Evaluation duration: 30 seconds.
- Severity: Warning.

Both alerts were tested by simulating application outages and generating HTTP 500 responses.

## Getting Started

### Prerequisites

Install the following:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Git (optional, for version control)

Ensure Docker Desktop is running before starting the project.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/application-monitoring-system.git
```

Navigate into the project directory:

```bash
cd application-monitoring-system
```

Replace `YOUR-USERNAME` with your GitHub username after publishing the repository.

### 2. Build and Start the Containers

Run:

```bash
docker compose up --build -d
```

This command builds the Flask application image, downloads the Prometheus and Grafana images if necessary, and starts all three services in the background.

### 3. Verify the Containers

Run:

```bash
docker compose ps
```

Confirm that the Flask application is healthy and all three containers are running.

To inspect application logs:

```bash
docker compose logs flask-app
```

To inspect all services:

```bash
docker compose logs
```

### 4. Access the Services

Once the containers are running, access the following URLs:

| Service | URL |
|---|---|
| Flask Application | http://localhost:5000 |
| Application Health | http://localhost:5000/health |
| Application Metrics | http://localhost:5000/metrics |
| Prometheus | http://localhost:9090 |
| Prometheus Alerts | http://localhost:9090/alerts |
| Grafana | http://localhost:3000 |

Grafana's default initial login is typically:

- Username: `admin`
- Password: `admin`

You may be prompted to change the password on your first login.

The Prometheus data source is configured automatically through Grafana provisioning.

The monitoring dashboard is created in Grafana and can be viewed after logging in.

## Testing and Validation

The following tests were performed to validate the monitoring system.

### 1. Application Health Check

Open:

```text
http://localhost:5000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

Prometheus should report the application as available:

```promql
up{job="flask-app"}
```

Expected value:

```text
1
```

### 2. Generate Application Traffic

Visit the following endpoint:

```text
http://localhost:5000/api/orders
```

This generates HTTP requests that are collected by Prometheus.

To inspect the total request count:

```promql
sum(http_requests_total)
```

To inspect the request rate:

```promql
sum(rate(http_requests_total[5m]))
```

### 3. Test Response Latency

Visit:

```text
http://localhost:5000/slow
```

This endpoint intentionally introduces a two-second delay.

The following PromQL query estimates the p95 response latency:

```promql
histogram_quantile(
  0.95,
  sum by (le) (
    rate(http_request_duration_seconds_bucket{endpoint="slow"}[15m])
  )
)
```

The result represents an estimated 95th percentile response duration in seconds.

### 4. Test Application Error Monitoring

Visit:

```text
http://localhost:5000/simulate-error
```

This endpoint intentionally generates an HTTP 500 response.

To inspect server errors:

```promql
sum(http_requests_total{status=~"5.."})
```

To calculate the HTTP server error rate used during testing:

```promql
sum(rate(http_requests_total{status=~"5.."}[5m]))
/
clamp_min(sum(rate(http_requests_total[5m])), 1)
```

A result of `0.05` represents a 5% error rate.

### 5. Test ApplicationDown Alert

Stop the Flask container:

```bash
docker compose stop flask-app
```

Prometheus should detect that the application is unavailable.

Check:

```promql
up{job="flask-app"}
```

Expected value:

```text
0
```

After the configured alert duration, the `ApplicationDown` alert should transition to Firing.

Restore the application:

```bash
docker compose start flask-app
```

Prometheus should eventually report the application as available again.

### 6. Test HighServerErrorRate Alert

Generate multiple HTTP 500 responses by visiting:

```text
http://localhost:5000/simulate-error
```

Monitor the error-rate query in Prometheus.

When the error rate remains above the configured 5% threshold for the required duration, `HighServerErrorRate` should transition to Firing.

Both alert rules were successfully triggered and tested during development.

## Stopping the Application

To stop and remove the containers and network:

```bash
docker compose down
```

To stop the services and also remove the named Grafana data volume:

```bash
docker compose down -v
```

**Note:** The second command deletes the persisted Grafana volume, including its stored dashboard and configuration data.

## Future Improvements

Potential enhancements include:

- Implementing formal Service Level Indicators (SLIs) and Service Level Objectives (SLOs).
- Adding alert notifications through email or messaging integrations.
- Integrating centralized log collection and analysis.
- Introducing distributed tracing.
- Adding automated testing and CI/CD pipelines.
- Deploying the application to a cloud environment.
- Exploring Kubernetes for container orchestration.
- Improving persistent storage and monitoring configuration.

## Learning Outcomes

This project provided practical experience with:

- Building and containerizing a Python web application.
- Managing multi-container services with Docker Compose.
- Instrumenting applications with Prometheus metrics.
- Writing PromQL queries to monitor application performance.
- Building Grafana dashboards.
- Configuring automated monitoring alerts.
- Simulating service failures and validating recovery.
- Understanding foundational SRE concepts, including availability, latency, monitoring, and alerting.

## Disclaimer

This is an educational SRE and observability project. It demonstrates foundational monitoring and alerting practices but is not intended for production deployment without additional security, persistence, scalability, and reliability improvements.

---

**Author:** Akuei Dok Minyang  
**Project:** Containerized Application Monitoring System