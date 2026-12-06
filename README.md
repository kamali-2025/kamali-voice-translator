# Kamali Two-Way Voice Translator

A responsive, two-way real-time voice and text translator supporting **Farsi (فارسی)**, **English**, **German (Deutsch)**, and **Spanish (Español)** across Windows desktop and iOS Safari.

---

## Key Features

* **Two-Way Speech Recognition & Synthesis:** Speak in either selected language and hear the translated response spoken aloud automatically.
* **All 12 Language Pairs:** Seamless bidirectional translation across Farsi, English, German, and Spanish.
* **Hybrid Translation Engine (`smart_engine.py`):** Fast online neural translation with automatic offline fallback via Argos Translate.
* **Desktop & Mobile Ready:** Runs as a standalone Windows desktop app window (`launch_translator.py`) and an iOS Home Screen Progressive Web App over HTTPS.

---

## Project Structure

| File | Description |
| :--- | :--- |
| `translator_app.py` | Main Flask web & voice translator server with HTTPS support |
| `cloud_app.py` | Cloud-ready Flask server configured for Gunicorn / Render deployment |
| `smart_engine.py` | Hybrid online + offline translation engine (`Farsi <-> English <-> German <-> Spanish`) |
| `launch_translator.py` | Windows desktop launcher starting the background server and standalone app window |
| `requirements.txt` | Python dependencies (`flask`, `gunicorn`) |

---

## Quick Start

```bash
pip install -r requirements.txt
python translator_app.py
```