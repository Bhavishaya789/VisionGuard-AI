<div align="center">

<img src="web_app/logo.png" alt="VisionGuard AI Logo" width="120" />

# VisionGuard AI

**AI-powered eye disease detection — fast, accurate, and accessible.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)](https://tensorflow.org)
[![EfficientNet](https://img.shields.io/badge/Model-EfficientNetB3-00d2ff?style=flat-square)](https://keras.io/api/applications/efficientnet/)
[![Accuracy](https://img.shields.io/badge/Accuracy-85%25-brightgreen?style=flat-square)](#model)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](web_app/LICENSE)

[Features](#features) · [Demo](#screenshots) · [Getting Started](#getting-started) · [Model Training](#model-training) · [Disclaimer](#disclaimer)

</div>

---

## What is VisionGuard AI?

VisionGuard AI is a full-stack medical web application that uses deep learning to detect eye diseases from retinal scan images. Upload a retina image, and the AI instantly classifies it as **Normal**, **Cataract**, or **Glaucoma** — complete with a confidence score, clinical advice, and Ayurvedic recommendations.

Built for accessibility and ease of use, it runs as both a **web app** (Flask) and a **desktop app** (CustomTkinter), with no cloud dependency required.

---

## Features

- **Retinal Image Analysis** — Upload or drag-and-drop a retina scan for instant AI diagnosis
- **Camera Capture** — Use your device camera directly in the browser
- **Confidence Scoring** — Animated confidence bar with per-class probability breakdown
- **Medical Advice** — Clinical and Ayurvedic advice tailored to the detected condition
- **Scan History** — Every prediction is saved per user for future reference
- **Nearby Doctors** — Map integration to find ophthalmologists near you
- **User Accounts** — Full auth system: register, login, profile management, password reset
- **Desktop App** — Standalone desktop version via CustomTkinter
- **Dark Futuristic UI** — Glassmorphism design with electric cyan accents

---

## Screenshots

> Dark medical-futuristic theme — deep navy backgrounds, electric cyan accents, glassmorphism cards.

| Login | Dashboard | Advice |
|:---:|:---:|:---:|
| Split-screen with glowing eye illustration | Drag-drop upload + animated result card | Clinical & Ayurvedic tabs |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.9+, Flask |
| ML / AI | TensorFlow 2.x, Keras, EfficientNetB3 |
| Image Processing | Pillow, OpenCV, NumPy |
| Database | SQLite |
| Frontend | HTML5, CSS3 (custom properties), Vanilla JS |
| Desktop | CustomTkinter |
| Fonts | Space Grotesk, DM Sans (Google Fonts) |
| Icons | Font Awesome 6 |

---

## Project Structure

```
VisionGuard/
├── web_app/
│   ├── app.py                  # Flask routes & application entry point
│   ├── utils.py                # Model config & image preprocessing
│   ├── database.py             # SQLite user & report management
│   ├── desktop_app.py          # Desktop GUI (CustomTkinter)
│   ├── requirements.txt        # Python dependencies
│   ├── start_app.bat           # Windows one-click launcher
│   ├── templates/
│   │   ├── index.html          # Main dashboard (upload + results)
│   │   ├── login.html          # Login page
│   │   ├── register.html       # Registration page
│   │   ├── profile.html        # User profile & edit
│   │   ├── advice.html         # Clinical + Ayurvedic advice
│   │   └── nearby_doctors.html # Doctor finder map
│   └── static/
│       ├── css/style.css       # Global stylesheet
│       ├── js/                 # Frontend scripts
│       └── uploads/            # User profile pictures
├── dataset/
│   ├── images/                 # Training dataset images
│   ├── labels.csv              # Image labels
│   ├── train_improved.py       # Model training script (EfficientNetB3)
│   ├── evaluate_model.py       # Model evaluation & confusion matrix
│   ├── check_dataset.py        # Dataset validation script
│   └── best_model_checkpoint.h5
└── artifacts/                  # Build artifacts & model outputs
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- pip
- A trained model file (`.h5`) — see [Model Training](#model-training)

### 1. Clone the repository

```bash
git clone https://github.com/your-username/visionguard-ai.git
cd visionguard-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r web_app/requirements.txt
```

### 4. Configure the model path

Open `web_app/utils.py` and set `MODEL_PATH` to your `.h5` model file:

```python
MODEL_PATH = 'dataset/best_model_checkpoint.h5'
```

### 5. Run the app

**Web app:**
```bash
cd web_app
python app.py
```
Open [http://localhost:5000](http://localhost:5000) in your browser.

**Desktop app:**
```bash
cd web_app
python desktop_app.py
```

**Windows one-click:**
```
Double-click start_app.bat
```

---

## Model

| Property | Value |
|---|---|
| Architecture | EfficientNetB3 |
| Input Size | 300 × 300 px |
| Classes | Normal, Cataract, Glaucoma |
| Current Accuracy | ~85% |
| Target Accuracy | 90%+ (after retraining) |
| Training Strategy | Two-phase: head-only → fine-tuning |

### Detected Conditions

| Condition | Description |
|---|---|
| Normal | No signs of eye disease detected |
| Cataract | Clouding of the eye's natural lens |
| Glaucoma | Optic nerve damage caused by elevated eye pressure |

---

## Model Training

To retrain or improve the model from scratch:

```bash
cd dataset

# Step 1 — Validate your dataset
python check_dataset.py

# Step 2 — Evaluate the current model (save as baseline)
python evaluate_model.py

# Step 3 — Train the improved model (30–90 min depending on hardware)
python train_improved.py
```

After training completes, update `MODEL_PATH` in `web_app/utils.py`:

```python
MODEL_PATH = 'dataset/improved_model.h5'
```

> **No GPU?** Reduce `PHASE1_EPOCHS = 10` and `PHASE2_EPOCHS = 20` in `train_improved.py`, or run on [Google Colab](https://colab.research.google.com) for free GPU access.

> **Out of memory?** Lower `BATCH_SIZE` from `16` to `8` or `4`.

---

## API Routes

| Method | Route | Description |
|---|---|---|
| GET | `/` | Dashboard (requires login) |
| GET/POST | `/login` | User login |
| GET/POST | `/register` | User registration |
| GET/POST | `/forgot-password` | Password reset |
| GET | `/logout` | Logout |
| GET | `/profile` | View profile |
| POST | `/update_profile` | Update profile info & picture |
| POST | `/predict` | Submit image for AI prediction |
| GET | `/history` | Fetch user scan history (JSON) |
| GET | `/advice` | View advice for a diagnosis |
| GET | `/nearby-doctors` | Nearby ophthalmologist finder |

---

## Contributing

Contributions are welcome. To get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'Add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## License

This project is licensed under the terms in [web_app/LICENSE](web_app/LICENSE).

---

## Disclaimer

<div align="center">

VisionGuard AI is intended for **educational and assistive purposes only**.
It is **not a substitute** for professional medical diagnosis or treatment.
Always consult a qualified ophthalmologist for any eye health concerns.

</div>

---

<div align="center">

Made with care for accessible healthcare technology.

</div>
