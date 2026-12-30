"""Small web service that exposes Prometheus metrics.

FAIL_RATE (0.0 to 1.0) makes that share of requests to / return HTTP 500,
so you can cause an incident on purpose and watch the SLO alert fire.
"""
import os
import random

from flask import Flask, Response, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)
REQUESTS = Counter("app_requests_total", "Requests to /", ["status"])


@app.get("/")
def index():
    failed = random.random() < float(os.getenv("FAIL_RATE", "0"))
    status = 500 if failed else 200
    REQUESTS.labels(status=str(status)).inc()
    return jsonify(ok=not failed, version=os.getenv("APP_VERSION", "local")), status


@app.get("/healthz")
def healthz():
    return "ok"


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
