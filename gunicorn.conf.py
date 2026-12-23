import os
import tempfile


def on_starting(server):
    server.redirect_dir = tempfile.TemporaryDirectory()
    os.environ['REDIRECT_STATE_DIR'] = server.redirect_dir.name


bind = "0.0.0.0:5000"
workers = 2
threads = 2
worker_class = "gthread"
worker_connections = 1000
timeout = 120
graceful_timeout = 30
keepalive = 5
accesslog = "-"
errorlog = "-"
loglevel = "info"
