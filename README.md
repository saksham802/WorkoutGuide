# WorkoutGuide — Real-Time AI Computer Vision Gym Coach & Form Analyzer

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.54+-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose%20Estimation-007ACC?logo=google&logoColor=white)](https://developers.google.com/mediapipe)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![Groq LLaMA-3](https://img.shields.io/badge/Groq-LLaMA%203.3%2070B-F55036?logo=meta&logoColor=white)](https://groq.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**WorkoutGuide** is an edge-first, browser-based computer vision fitness coach and biomechanical form evaluator. It captures live webcam video streams via WebRTC, detects 33 3D skeletal landmarks at 30+ FPS using Google MediaPipe, computes real-time joint kinematics, counts valid repetitions via a state machine, and generates context-aware, low-latency audio coaching cues using Groq LLaMA 3.3.

---

## Key Highlights & Technical Capabilities

- **Real-Time 33-Keypoint Pose Estimation**: Sub-second joint coordinate inference executing locally via MediaPipe Pose Landmarker at 30+ frames per second.
- **Biomechanical Angle & Kinematic Evaluation**:
  - **Squats**: Evaluates knee flexion depth ($< 100^\circ$) and torso inclination ($> 130^\circ$) to detect inadequate depth and excessive forward lean.
  - **Push-ups**: Tracks elbow flexion ($< 90^\circ$), overhead lockout ($> 160^\circ$), and head-to-heel spine alignment to flag sagging or piked hips.
  - **Shoulder Press**: Monitors overhead lockout extension ($> 165^\circ$) and flags excessive lumbar hyperextension.
  - **Biceps Curls**: Calculates elbow flexion ($< 45^\circ$), full extension ($> 150^\circ$), and monitors torso momentum to catch swinging.
  - **Lunges**: Assesses lead knee flexion and vertical trunk balance.
- **Event-Driven Voice Coaching Engine**: Evaluates workout state transitions (`workout_started`, `set_completed`, `workout_completed`, `form_fault`) and delivers motivational audio cues through Groq LLaMA 3.3 and Google Text-to-Speech (gTTS).
- **In-Camera HUD & Telemetry**: OpenCV HUD overlay rendering dynamic angle measurements, rep indicators, skeletal lines, and frame boundary warnings.
- **Session Persistence & Analytics**: SQLite relational database tracking session volume, completed sets, reps, and active duration, with integrated volume charts and CSV export.
- **Zero-Data Privacy**: Video processing runs 100% on the athlete's local machine; video frames are never transmitted over external networks.

---

## System Architecture

```text
 Webcam Video Feed
        │
        ▼ (WebRTC Stream)
 [MediaPipe Pose Landmarker] ──► 33 3D Coordinate Landmarks
        │
        ▼
 [Biomechanical Kinematic Engine]
   ├── Squat Detector (Knee Flexion & Torso Inclination)
   ├── Push-up Detector (Elbow Flexion & Spine Alignment)
   ├── Shoulder Press Detector (Overhead Lockout Extension)
   ├── Bicep Curl Detector (Elbow Flexion & Torso Swing)
   └── Lunge Detector (Lead Knee Flexion & Trunk Balance)
        │
        ▼
 [Finite State Machine (FSM) Repetition Counter]
        │
        ├──► [Local SQLite Database] (History, Stats & CSV Export)
        │
        ▼ (Trigger on Form Fault / Set Completion)
 [Groq LLaMA 3.3 70B Voice Coach] (<200ms Inference)
        │
        ▼
 [gTTS Speech Synthesizer]
        │
        ▼ (Audio Autoplay)
 Athlete Speaker / Headphones
```

---

## Biomechanical Angle Thresholds & Form Rules

| Exercise | Primary Joint Tracked | Bottom Trigger | Top / Lockout Trigger | Biomechanical Validation Checks |
| :--- | :--- | :--- | :--- | :--- |
| **Squats** | Hip $\rightarrow$ Knee $\rightarrow$ Ankle | $< 100^\circ$ (Deep / Parallel) | $> 160^\circ$ (Standing) | Torso incline $> 130^\circ$; flags forward lean |
| **Push-ups** | Shoulder $\rightarrow$ Elbow $\rightarrow$ Wrist | $< 90^\circ$ (Chest down) | $> 160^\circ$ (Full lockout) | Spine collinearity; flags hip sagging or piking |
| **Shoulder Press** | Shoulder $\rightarrow$ Elbow $\rightarrow$ Wrist | $< 90^\circ$ (Shoulder height) | $> 165^\circ$ (Overhead lockout) | Full overhead extension; lumbar arch check |
| **Biceps Curls** | Shoulder $\rightarrow$ Elbow $\rightarrow$ Wrist | $< 45^\circ$ (Peak contraction) | $> 150^\circ$ (Full extension) | Torso momentum check; flags elbow drift |
| **Lunges** | Hip $\rightarrow$ Lead Knee $\rightarrow$ Ankle | $< 100^\circ$ (Lunge depth) | $> 155^\circ$ (Standing) | Lead knee tracking; vertical trunk balance |

---

## Project Structure & Architecture

```text
WorkoutGuide/
├── core/
│   ├── __init__.py
│   └── base_exercise.py          # Abstract base class for joint angle vector calculations
├── detectors/
│   ├── __init__.py
│   ├── squat.py                  # Squat depth & back inclination logic
│   ├── pushups.py                # Push-up flexion & hip sag detection
│   ├── shoulder_press.py         # Overhead lockout extension detector
│   ├── bicep_curls.py            # Bicep curl detector & torso swing check
│   └── lunges.py                 # Lunge depth & balance detector
├── ml_models/
│   ├── __init__.py
│   └── pose_landmarker_full.task # Google MediaPipe full pose detection model
├── services/
│   ├── __init__.py
│   ├── auth/
│   │   └── login_wall.py         # Athlete onboarding & guest demo profiles
│   ├── coaching/
│   │   ├── llm.py                # Groq API client integration
│   │   ├── tts.py                # Text-to-speech audio synthesizer
│   │   └── voice_pipeline.py     # Feedback event queue & rate limiter
│   ├── config/
│   │   └── workout_config.py     # Biomechanical metrics, skeleton topology & prompts
│   ├── persistence/
│   │   └── excercise_repo.py     # SQLite persistence layer & analytics queries
│   ├── state/
│   │   └── session_default.py    # Streamlit session state initialization
│   ├── tracking/
│   │   └── metrics.py            # Real-time WebRTC frame synchronization
│   ├── ui/
│   │   └── style_loader.py       # Custom dark CSS theme & UI layout components
│   └── vision/
│       └── video_processor.py    # WebRTC VideoProcessorBase with OpenCV HUD
├── .env.example                  # Environment configuration template
├── .gitignore                    # Git exclusion rules
├── main.py                       # Application entry point
├── requirements.txt              # Standard package dependencies
└── README.md                     # Project documentation
```

---

## Getting Started

### 1. Prerequisites
- **Python**: Version 3.10, 3.11, or 3.12
- **Webcam**: Any standard built-in or USB camera
- **Groq API Key** *(Optional)*: Free key from [Groq Console](https://console.groq.com) for real-time AI voice feedback.

### 2. Installation

Clone this repository and create an isolated virtual environment:

```bash
git clone https://github.com/saksham802/WorkoutGuide.git
cd WorkoutGuide

python -m venv .venv
```

Activate the virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Environment Setup

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Add your Groq API key:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

*(Note: The app runs in offline fallback mode if no API key is provided; computer vision pose tracking and rep counting operate fully without an internet connection).*

### 4. Running the Application

Launch the Streamlit app:
```bash
streamlit run main.py
```

Open your browser at `http://localhost:8501`.

---

## Engineering Highlights for Technical Reviewers

- **State Machine Repetition Counter**: Uses hysteresis thresholds ($< 100^\circ$ down, $> 160^\circ$ up) to eliminate false triggers caused by camera jitter or small tremors.
- **Decoupled Architecture**: Vision processing runs asynchronously in a dedicated worker thread (`VideoProcessorBase`), decoupling 30 FPS computer vision inference from the Streamlit UI event loop.
- **Safe Persistence**: SQLite transactions utilize parameterization to prevent SQL injection and PRAGMA foreign keys to enforce relational integrity.
- **Rate-Limited Audio Pipeline**: The voice coaching subsystem implements adaptive cooldowns (5-second debounce) to avoid voice queue saturation while prioritizing critical safety cues.

---

## License

This project is licensed under the [MIT License](LICENSE).
