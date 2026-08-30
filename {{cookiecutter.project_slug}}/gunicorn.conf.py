"""Gunicorn defaults suitable for systemd and container deployments."""

import multiprocessing
import os

bind = os.getenv("GUNICORN_BIND", "127.0.0.1:8000")
default_workers = min(max(2, multiprocessing.cpu_count()), 8)
workers = int(os.getenv("GUNICORN_WORKERS", str(default_workers)))
worker_class = "gthread"
threads = int(os.getenv("GUNICORN_THREADS", "2"))
timeout = int(os.getenv("GUNICORN_TIMEOUT", "30"))
graceful_timeout = 30
max_requests = 1000
max_requests_jitter = 50
accesslog = "-"
errorlog = "-"
capture_output = True
