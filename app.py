from functools import wraps
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask import Flask, request, Response, session, render_template, url_for, jsonify, abort, redirect
from dotenv import load_dotenv
from datetime import datetime
from collections import deque
import queue
import uuid
import os
import tempfile
from pathlib import Path

load_dotenv()

admin_hash = os.getenv('ADMIN_HASH')
secret_key = os.getenv('SECRET_KEY')

app = Flask(__name__)
app.config['SECRET_KEY'] = secret_key
app.secret_key = secret_key
port = 4000
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
DB_PATH = os.path.join(DATA_DIR, 'writeups.db')

start_time = datetime.now()
ph = PasswordHasher()
requests_storage = []
announcers = []
recent_requests = deque(maxlen = 3)
request_count = 0
redirect_url = 'http://exaple.com'

@app.before_request
def count_requests():
    if request.path.startswith(('/static', '/api', '/favicon.ico')):
        return
    global request_count, recent_requests
    recent_requests.append({
        'id': request_count,
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'path': request.path,
        'method': request.method,
    })
    request_count += 1

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('is_admin'):
            return f(*args, **kwargs)
        if request.path.startswith('/api/'):
            abort(403)
        return render_template('no-permission.html', alert='Login required to access this feature.', redirect='/login')
    return decorated_function

@app.context_processor
def inject_login():
    return {
        'login': 'is_admin' in session
    }

@app.errorhandler(403)
def error_403(error):
    return render_template(
        'error.html',
        error_code = 403,
        error_message = 'Unauthorized'
    ),403

@app.errorhandler(404)
def error_404(error):
    return render_template(
        'error.html',
        error_code = 404,
        error_message = 'Not Found'
    ),404

@app.errorhandler(500)
def error_500(error):
    return render_template(
        'error.html',
        error_code = 500,
        error_message = 'Internal Server Error'
    ),500

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/status', methods=['GET'])
def status():
    uptime = int((datetime.now() - start_time).total_seconds())
    days, remaining = divmod(uptime, 86400)
    hours, remaining = divmod(remaining, 3600)
    minutes, seconds = divmod(remaining, 60)
    parts = [(days, '일'), (hours, '시간'), (minutes, '분'), (seconds, '초')]
    uptime_text = ' '.join(f'{value}{unit}' for value, unit in parts if value) or '0초'
    return render_template('status.html', request_count=request_count,
                           uptime=uptime, uptime_text=uptime_text)

@app.route('/requestbin')
@admin_required
def requestbin():
    return render_template('requestbin.html')


@app.route('/req', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
@app.route('/req/<path:subpath>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def catch_request(subpath=None):
    headers_str = '\n'.join([f'{k}: {v}' for k, v in request.headers.items()])
    body_str = request.get_data(as_text=True) or ''
    raw_http = f'{request.method} {request.path} HTTP/1.1\n{headers_str}\n\n{body_str}'

    req_data = {
        'id': str(uuid.uuid4())[:8],
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'method': request.method,
        'path': request.path,
        'args': dict(request.args),
        'headers': dict(request.headers),
        'body': request.get_data(as_text=True),
        'ip': request.remote_addr,
        'raw_http': raw_http
    }
    requests_storage.insert(0, req_data)
    if len(requests_storage) > 100:
        requests_storage.pop()
    for i in reversed(range(len(announcers))):
        try:
            announcers[i].put('data: update\n\n')
        except:
            announcers.pop(i)
    return {'status': 'good'}, 200

@app.route('/api/requests')
@admin_required
def get_requests():
    return jsonify({'requests': requests_storage})

@app.route('/api/requests/delete', methods=['POST'])
@admin_required
def delete_requests():
    global requests_storage
    data = request.get_json()
    ids = data.get('ids', [])
    requests_storage = [req for req in requests_storage if req['id'] not in ids]
    return jsonify({
        'status': 'success',
        'message': f'{len(ids)} requests has been deleted.'
    })

@app.route('/api/stream')
@admin_required
def api_stream():
    q = queue.Queue()
    announcers.append(q)
    def event_stream():
        while True:
            yield q.get()
    return Response(event_stream(), mimetype = 'text/event-stream')

@app.route('/api/status')
def api_status():
    return jsonify({
        'uptime': (datetime.now() - start_time).total_seconds(),
        'request_count': request_count,
        'requests': list(recent_requests)
    })

def current_redirect_url():
    # Gunicorn workers share a temporary directory for the server's lifetime.
    if directory := os.getenv('REDIRECT_STATE_DIR'):
        try:
            return (Path(directory) / 'url').read_text(encoding='utf-8')
        except FileNotFoundError:
            pass
    return redirect_url


@app.route('/redirector', methods=['GET', 'POST'])
@admin_required
def redirector():
    global redirect_url
    if request.method == 'POST':
        url = request.form.get('url', '').strip()
        if url and '\r' not in url and '\n' not in url:
            if not url.lower().startswith(('http://', 'https://')):
                url = 'https://' + url
            if directory := os.getenv('REDIRECT_STATE_DIR'):
                with tempfile.NamedTemporaryFile('w', dir=directory, encoding='utf-8', delete=False) as state:
                    state.write(url)
                os.replace(state.name, Path(directory) / 'url')
            redirect_url = url
    return render_template('redirector.html', currentUrl=current_redirect_url())

@app.route('/redirect', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
def handle_redirect():
    return redirect(current_redirect_url(), code=307)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if not admin_hash:
            return render_template('login.html', error='Server configuration error: ADMIN_HASH is missing')

        pw = request.form.get('password')
        try:
            if ph.verify(admin_hash, pw):
                session['is_admin'] = True
                return render_template('login.html', alert='Login success', redirect=url_for('index'))
        except VerifyMismatchError:
            return render_template('login.html', error='Wrong password')
        except Exception as e:
            return render_template('login.html', error='An error occurred while verifying the password ({e})'.format(e=e))
    if session.get('is_admin'):
        return render_template('login.html', alert='You already have permission', redirect=url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return render_template('login.html', alert='Logout complete', redirect=url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port, threaded=True)
