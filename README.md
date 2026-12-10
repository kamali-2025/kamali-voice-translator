# 🎙️ Kamali Two-Way Voice Translator — Multilingual Speech & RTL Engine v2.0

**Created by Dr. Alireza Kamali Dehkordi** | *Computational Biologist, Cybersecurity Analyst & Python Developer*

[![Python 3.10+](https://shields.io)](https://python.org)
[![Platform](https://shields.io)](#)
[![Languages](https://shields.io)](#)

**Kamali Two-Way Voice Translator** is a real-time, bidirectional spoken and typed translation desktop application built in Python. Designed for seamless cross-language conversation across **Persian (فارسی)**, **English**, **German (Deutsch)**, and **Spanish (Español)**, it combines live microphone speech recognition, neural translation, natural text-to-speech playback, and automatic right-to-left (RTL) Persian typography inside a sleek local HTTPS desktop window.

---

## ✨ What's New in v2.0
- **🇮🇷 Automatic RTL Persian Typography:** Automatically switches input and output panels to right-to-left (`dir="rtl"`) layout with enhanced Persian font sizing whenever Farsi (`فارسی`) is selected.
- **📋 One-Click Copy & Replay (`Copy Translation` & `Speak Again`):** Instant clipboard copy with visual confirmation alongside one-click audio replay.
- **🔒 Local HTTPS Desktop Launch (`launch_translator.py`):** Self-signed TLS (`cert.pem` / `key.pem`) ensures uninterrupted browser microphone access on Windows.
- **📦 Standalone Windows Executable (`KamaliVoiceTranslator.exe`):** Self-contained single-file binary bundled with custom iconography (`translator.ico`)—no Python installation required.

---

## 🏗️ Architecture & Modules

| Module | Role | Capabilities |
| :--- | :--- | :--- |
| **`launch_translator.py`** | Desktop Launcher | Starts the local HTTPS Flask server in the background, verifies health, and opens a dedicated frameless app window. |
| **`translator_app.py`** | Bidirectional UI & API | Glassmorphism dark-mode interface, dual mic triggers (`A -> B` and `B -> A`), automatic RTL Persian rendering, clipboard copy, and TTS endpoints. |
| **`smart_engine.py`** | Translation & Speech Engine | Handles multilingual translation routing and speech synthesis across Farsi, English, German, and Spanish. |

---

## 🚀 Quick Start

### Option 1: Standalone Windows Executable (Recommended)
1. Download **`KamaliVoiceTranslator.exe`** from the **Releases** page.
2. Double-click **`KamaliVoiceTranslator.exe`** to launch **Kamali Two-Way Voice Translator v2.0**.

### Option 2: Run from Python Source
```bash
pip install -r requirements.txt
python launch_translator.py
```

---

## 🔗 Author & Portfolio
- **Portfolio:** [kamali-2025.github.io](https://github.io)
- **GitHub:** [@kamali-2025](https://github.com/kamali-2025)
- **YouTube:** [Science & Molecular Biology Channel](https://youtube.com)
