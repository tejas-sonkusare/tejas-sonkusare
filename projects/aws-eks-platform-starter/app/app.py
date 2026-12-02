from flask import Flask, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple

app = Flask(__name__)
REQUESTS = Counter("platform_demo_http_requests_total", "Total HTTP requests", ["endpoint"])

@app.get("/")
def index():
    REQUESTS.labels(endpoint="/").inc()
    return jsonify(service="platform-demo", status="ok")

@app.get("/health")
def health():
    return jsonify(status="healthy"), 200

@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
