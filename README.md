# AI Smart Student Performance Analyzer

A hybrid AI web application combining machine learning (Random Forest) and Natural Language Processing (TF-IDF + Logistic Regression) to analyze student academic performance and mental wellness indicators, predicting risk levels with explainable feature importance and personalized recommendations.

[![CI](https://github.com/nfsprogramming/AI-Smart-Perfomance-Anlayzer/actions/workflows/ci.yml/badge.svg)](https://github.com/nfsprogramming/AI-Smart-Perfomance-Anlayzer/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Python: 3.9+](https://img.shields.io/badge/Python-3.9+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000.svg?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)

**Live Demo**: [ai-smart-perfomance-anlayzer.onrender.com](https://ai-smart-perfomance-anlayzer.onrender.com)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture & ML Pipeline](#architecture--ml-pipeline)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Docker](#docker)
- [API Reference](#api-reference)
- [Running Tests](#running-tests)
- [Production Deployment](#production-deployment)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Student academic performance is deeply tied to physical and emotional well-being. Traditional grading systems only evaluate outcome metrics (such as test marks or attendance), often missing early signs of burnout, sleep deprivation, or excessive screen time.

The **AI Smart Student Performance Analyzer** addresses this gap by accepting both **quantitative academic/lifestyle metrics** and **qualitative student journal entries**, processing them through a weighted ensemble model to classify risk into **LOW RISK**, **MEDIUM RISK**, or **HIGH RISK**. It breaks down the primary factors driving the prediction and suggests actionable next steps.

---

## Key Features

- **Hybrid Prediction Engine**: Integrates structured academic/lifestyle data with unstructured qualitative sentiment.
- **Dual-Model Weighted Ensemble**:
  - **Random Forest Classifier (70% weight)**: Analyzes numerical indicators (`marks`, `attendance`, `sleep_hours`, `screen_time`, `assignment_delay`).
  - **TF-IDF + Logistic Regression (30% weight)**: Processes text sentiment and stress markers from student feedback.
- **Explainability (Feature Importance)**: Extracts and ranks feature weights from the Random Forest model so educators and students understand why a risk score was assigned.
- **Tailored Recommendations**: Dynamically generates targeted guidance (e.g., sleep hygiene goals, screen time reduction, mentor intervention) based on specific risk factors.
- **Hardened API & Frontend**: Includes strict numeric range and type validation, request size limits, sliding-window rate limiting, HTTP security headers (CSP, `X-Frame-Options`, `X-Content-Type-Options`), configurable CORS, and XSS-safe DOM rendering.
- **Modern Glassmorphic Interface**: Built with Tailwind CSS, dynamic confidence distribution bars, responsive form controls, and asynchronous prediction handling.
- **Automated Testing Suite**: Verified with 12 unit tests covering data cleaning, ensemble predictions, input validation, rate limiting, security headers, and REST endpoints.

---

## Architecture & ML Pipeline

```text
[Student Input]
   ├── Tabular Data (Marks, Attendance, Sleep, Screen Time, Delay)
   │        │
   │        └──> [Random Forest Classifier] ──> [Tabular Probabilities (70%)]
   │                                                         │
   └── Qualitative Feedback (Journal / Reflections)         │
            │                                                ├──> [Weighted Ensemble] ──> Risk Profile & Badges
            └──> [TF-IDF Vectorizer]                         │
                     │                                       │
                     └──> [Logistic Regression] ───> [NLP Probabilities (30%)]
```

---

## Tech Stack

- **Backend**: Python 3.9+, [Flask](https://flask.palletsprojects.com/), [Flask-CORS](https://flask-cors.readthedocs.io/), [Gunicorn](https://gunicorn.org/)
- **Machine Learning & NLP**: [scikit-learn](https://scikit-learn.org/), [pandas](https://pandas.pydata.org/), [numpy](https://numpy.org/)
- **Frontend**: HTML5, Vanilla JavaScript (ES6+), [Tailwind CSS](https://tailwindcss.com/) (CDN), [Inter Font](https://fonts.google.com/specimen/Inter)
- **Containers & CI/CD**: Docker, Docker Compose, GitHub Actions, Render

---

## Project Structure

```text
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI matrix workflow
├── models/
│   ├── __init__.py             # Models package initialization
│   └── hybrid_model.py         # Hybrid ML & NLP model implementation
├── static/
│   ├── favicon.png             # Application favicon asset
│   └── script.js               # Frontend submission and DOM rendering logic
├── templates/
│   └── index.html              # Responsive Tailwind dashboard interface
├── tests/
│   ├── __init__.py             # Tests package initialization
│   ├── test_app.py             # Flask route, validation, & security test suite
│   └── test_model.py           # ML model, NLP, & recommendation test suite
├── .dockerignore               # Docker build context exclusions
├── .env.example                # Environment variable template
├── .gitignore                  # Git ignore specifications
├── app.py                      # Flask server application entry point
├── docker-compose.yml          # Production Docker Compose configuration
├── Dockerfile                  # Multi-stage non-root production container
├── LICENSE                     # MIT License
├── pyproject.toml              # Build system & package metadata
├── README.md                   # Repository documentation
└── requirements.txt            # Python dependencies
```

---

## Prerequisites

- **Python**: Version 3.9 or higher (tested on Python 3.10, 3.11, and 3.12)
- **pip**: Python package installer
- **Docker & Docker Compose** (optional, for containerized deployment)

---

## Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/nfsprogramming/AI-Smart-Perfomance-Anlayzer.git
   cd AI-Smart-Perfomance-Anlayzer
   ```

2. **Create and Activate a Virtual Environment**:
   - **Linux / macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - **Windows (Command Prompt / PowerShell)**:
     ```powershell
     python -m venv .venv
     .venv\Scripts\activate
     ```

3. **Install Dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---

## Configuration

Copy `.env.example` to `.env` and adjust values as needed:

```bash
cp .env.example .env
```

| Variable | Default | Description |
| --- | --- | --- |
| `FLASK_DEBUG` | `false` | Enable Flask debug mode (`false` in production) |
| `HOST` | `127.0.0.1` | Bind host for local `python app.py` runs |
| `PORT` | `5000` | Server listening port |
| `CORS_ORIGINS` | *(empty)* | Comma-separated allowed origins for `/predict` (same-origin only when empty) |
| `RATE_LIMIT_PER_MINUTE` | `60` | Max `/predict` requests per minute per client IP (`0` disables) |
| `MAX_CONTENT_LENGTH` | `16384` | Maximum request payload size in bytes |
| `TRUST_PROXY` | `false` | Set `true` behind a reverse proxy to trust `X-Forwarded-*` headers |
| `LOG_LEVEL` | `INFO` | Application logging level |

---

## Running the Application

### Development Mode

Run the Flask application directly (debug mode is disabled by default):
```bash
python app.py
```
Open `http://127.0.0.1:5000/` in your browser.

### Production WSGI Mode

Run using Gunicorn:
```bash
gunicorn --workers 2 --threads 4 --bind 0.0.0.0:5000 app:app
```

---

## Docker

Run the application with Docker and Gunicorn without installing Python locally.

1. **Create your environment file** (optional; defaults are provided):
   ```bash
   cp .env.example .env
   ```

2. **Build and start the container**:
   ```bash
   docker compose up --build -d
   ```

3. **Open the application**:
   Navigate to `http://localhost:5000` in your browser (health endpoint: `http://localhost:5000/health`).

4. **Useful Docker commands**:
   ```bash
   # View live logs
   docker compose logs -f

   # Stop containers
   docker compose down

   # Stop containers and reset persistent volumes
   docker compose down -v
   ```

---

## API Reference

### Health & UI Root

- **`GET /`**: Renders the dashboard HTML page.
- **`GET /health`**: Returns `{"status": "ok"}` (`200 OK`) for container/load-balancer healthchecks.
- **`GET /favicon.ico`**: Serves the application favicon (`static/favicon.png`).

### Prediction Endpoint

- **`POST /predict`**
  - **Headers**: `Content-Type: application/json`
  - **Request Body** (validated bounds: `marks` 0–100, `attendance` 0–100, `sleep_hours` 0–24, `screen_time` 0–24, `assignment_delay` 0–365, `feedback` max 5000 chars):
    ```json
    {
      "marks": 85.0,
      "attendance": 90.0,
      "sleep_hours": 7.0,
      "screen_time": 3.0,
      "assignment_delay": 0.0,
      "feedback": "Feeling motivated and enjoying the coursework!"
    }
    ```
  - **Success Response (`200 OK`)**:
    ```json
    {
      "prediction": {
        "final_probs": [0.82, 0.12, 0.06],
        "nlp_probs": [0.75, 0.15, 0.10],
        "rf_probs": [0.85, 0.10, 0.05],
        "risk_index": 0,
        "risk_label": "LOW RISK 🟢"
      },
      "feature_importance": {
        "attendance": 0.32,
        "marks": 0.28,
        "sleep_hours": 0.18,
        "screen_time": 0.12,
        "assignment_delay": 0.10
      },
      "recommendations": [
        "Risk Level is LOW. Keep up the good work!"
      ]
    }
    ```
  - **Error Responses**:
    - `400 Bad Request`: Invalid JSON, non-finite numbers, missing fields, or out-of-range values.
    - `413 Payload Too Large`: Request body exceeds `MAX_CONTENT_LENGTH`.
    - `429 Too Many Requests`: Client exceeded `RATE_LIMIT_PER_MINUTE`.

---

## Running Tests

Run the test suite using Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

All 12 tests validate:
- Text cleaning and regex normalization
- Model prediction payload structure and risk index boundaries
- Feature importance calculations
- Rule-based dynamic recommendation logic
- HTTP status codes and responses for `/`, `/health`, `/favicon.ico`, and `/predict`
- Input validation (nulls, `NaN`, out-of-bounds values, non-string feedback)
- HTTP security headers and `/predict` rate limiting

---

## Production Deployment

The application is deployed on [Render](https://render.com) using Gunicorn WSGI.

To deploy your own instance on Render:
1. Create a **New Web Service** connected to your repository fork.
2. Set **Environment** to `Python 3` (or `Docker` using the included `Dockerfile`).
3. Set **Build Command** to:
   ```bash
   pip install -r requirements.txt
   ```
4. Set **Start Command** to:
   ```bash
   gunicorn --workers 2 --threads 4 app:app
   ```
5. Set `TRUST_PROXY=true` in Render environment variables.

---

## Known Limitations

- **Baseline Dataset**: The startup model trains on a standard representative dummy baseline. In larger production settings, connect a persistent database or pre-serialize model artifacts using `joblib`.
- **Language Support**: The NLP TF-IDF vectorizer is currently configured for English feedback entries.
- **In-Memory Rate Limiting**: The built-in rate limiter stores counters per worker process; for multi-worker or multi-instance deployments, use Redis-backed rate limiting or an upstream reverse-proxy rate limiter.

---

## Contributing

Contributions, bug reports, and enhancements are welcome!
1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/new-capability`).
3. Ensure all unit tests pass (`python -m unittest discover -s tests -p "test_*.py"`).
4. Commit your changes (`git commit -m "Add new capability"`).
5. Push to the branch (`git push origin feature/new-capability`).
6. Open a Pull Request.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
