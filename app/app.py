
import time
import logging

from flask import Flask, jsonify, request, g, abort
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from werkzeug.wrappers import Response

app = Flask(__name__)

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Count HTTP requests
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"]
)

# Measure request response times
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request processing time",
    ["endpoint"]
)


# Record when a request starts
@app.before_request
def before_request():
    g.start_time = time.time()


# Record metrics when a request finishes
@app.after_request
def after_request(response):

    # Do not count Prometheus scraping its own metrics
    if request.endpoint != "metrics":

        duration = time.time() - g.start_time

        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.endpoint or "unknown",
            status=response.status_code
        ).inc()

        REQUEST_LATENCY.labels(
            endpoint=request.endpoint or "unknown"
        ).observe(duration)

        logger.info(
            "%s %s - %s - %.4fs",
            request.method,
            request.path,
            response.status_code,
            duration
        )

    return response


# Home endpoint
@app.route("/")
def home():
    return jsonify({
        "message": "Application Monitoring System is running"
    })


# Health check endpoint
@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    }), 200


# Simulate an API request
@app.route("/api/orders")
def orders():
    return jsonify({
        "orders": [
            {"id": 1, "item": "Laptop"},
            {"id": 2, "item": "Keyboard"},
            {"id": 3, "item": "Monitor"}
        ]
    })


# Simulate a slow application response
@app.route("/slow")
def slow():
    time.sleep(2)

    return jsonify({
        "message": "Slow request completed"
    })


# Simulate an application failure
@app.route("/simulate-error")
def simulate_error():
    logger.error("Simulated application failure")
    abort(500)


# Expose metrics to Prometheus
@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        mimetype=CONTENT_TYPE_LATEST
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
