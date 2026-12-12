from collections import defaultdict, deque
import logging
import math
import os
import threading
import time

from flask import Flask, jsonify, render_template, request, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from models.hybrid_model import HybridMentalHealthModel, get_dummy_data

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['MAX_CONTENT_LENGTH'] = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024))
app.config['JSON_SORT_KEYS'] = False

if os.environ.get('TRUST_PROXY', 'false').lower() == 'true':
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

# Configure CORS: restrict to explicit origins if CORS_ORIGINS is set; otherwise same-origin only
_cors_origins_raw = os.environ.get('CORS_ORIGINS', '').strip()
if _cors_origins_raw:
    _cors_origins = [o.strip() for o in _cors_origins_raw.split(',') if o.strip()]
    CORS(app, resources={r'/predict': {'origins': _cors_origins}})

logging.basicConfig(level=os.environ.get('LOG_LEVEL', 'INFO').upper())
logger = logging.getLogger(__name__)

# Initialize and train the model on startup
model = HybridMentalHealthModel()
model.train(get_dummy_data())

# Thread-safe in-memory sliding-window rate limiter for /predict
_rate_limit_lock = threading.Lock()
_request_timestamps = defaultdict(deque)
RATE_LIMIT_PER_MINUTE = int(os.environ.get('RATE_LIMIT_PER_MINUTE', 60))

NUMERIC_BOUNDS = {
    'marks': (0.0, 100.0),
    'attendance': (0.0, 100.0),
    'sleep_hours': (0.0, 24.0),
    'screen_time': (0.0, 24.0),
    'assignment_delay': (0.0, 365.0),
}
MAX_FEEDBACK_LENGTH = 5000


def _is_rate_limited(client_ip: str) -> bool:
    if app.config.get('TESTING') and not app.config.get('ENABLE_RATE_LIMIT_IN_TESTS', False):
        return False
    if RATE_LIMIT_PER_MINUTE <= 0:
        return False
    now = time.monotonic()
    window_start = now - 60.0
    with _rate_limit_lock:
        timestamps = _request_timestamps[client_ip]
        while timestamps and timestamps[0] < window_start:
            timestamps.popleft()
        if len(timestamps) >= RATE_LIMIT_PER_MINUTE:
            return True
        timestamps.append(now)
        return False


def _validate_student_payload(data):
    if not isinstance(data, dict):
        return None, 'Request body must be a JSON object'

    student_data = {}
    for field, (min_val, max_val) in NUMERIC_BOUNDS.items():
        raw_val = data.get(field)
        if raw_val is None or isinstance(raw_val, bool):
            return None, f'Missing or invalid numeric value for "{field}"'
        try:
            num_val = float(raw_val)
        except (TypeError, ValueError):
            return None, f'Invalid numeric value for "{field}"'
        if not math.isfinite(num_val):
            return None, f'"{field}" must be a finite number'
        if num_val < min_val or num_val > max_val:
            return None, f'"{field}" must be between {min_val:g} and {max_val:g}'
        student_data[field] = num_val

    feedback = data.get('feedback', '')
    if not isinstance(feedback, str):
        return None, '"feedback" must be a string'
    feedback = feedback.strip()
    if len(feedback) > MAX_FEEDBACK_LENGTH:
        return None, f'"feedback" must not exceed {MAX_FEEDBACK_LENGTH} characters'
    student_data['feedback'] = feedback

    return student_data, None


@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' https://cdn.tailwindcss.com; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    )
    if request.is_secure or request.headers.get('X-Forwarded-Proto') == 'https':
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'}), 200


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.png',
        mimetype='image/png',
    )


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    client_ip = request.remote_addr or 'unknown'
    if _is_rate_limited(client_ip):
        return jsonify({'error': 'Rate limit exceeded. Please try again later.'}), 429

    data = request.get_json(silent=True)
    student_data, error_msg = _validate_student_payload(data)
    if error_msg:
        return jsonify({'error': error_msg}), 400

    try:
        result = model.predict(student_data)
        recommendations = model.get_recommendations(result['risk_index'], student_data)
        feature_importance = model.get_feature_importance()
    except Exception:
        logger.exception('Prediction failed')
        return jsonify({'error': 'An internal error occurred while processing the prediction.'}), 500

    return jsonify({
        'prediction': result,
        'recommendations': recommendations,
        'feature_importance': feature_importance,
    })


@app.errorhandler(413)
def request_entity_too_large(_err):
    return jsonify({'error': 'Request payload too large.'}), 413


@app.errorhandler(HTTPException)
def handle_http_exception(err):
    if request.path.startswith('/predict') or request.accept_mimetypes.best == 'application/json':
        return jsonify({'error': err.description}), err.code
    return err


@app.errorhandler(Exception)
def handle_unexpected_exception(_err):
    logger.exception('Unhandled application error')
    return jsonify({'error': 'Internal server error.'}), 500


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host=host, port=port)
