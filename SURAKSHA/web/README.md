# SURAKSHA - Driver Drowsiness Detection System

## 🚗 About Project
SURAKSHA is an AI-based driver monitoring system that detects drowsiness using real-time eye analysis (EAR + Face Mesh) and alerts the driver instantly.

---

## 🧠 Technologies Used
- Python
- OpenCV
- MediaPipe Face Mesh
- Bluetooth communication
- HTML/CSS/JavaScript (Dashboard)

---

## ⚙️ How It Works
1. Camera captures driver's face
2. EAR (Eye Aspect Ratio) is calculated
3. If eyes remain closed for a short time:
   - System detects drowsiness
   - Sends alert to web dashboard
   - Triggers sound + warning

---

## 📁 Project Structure
- python_backend → AI detection system
- web → UI dashboard (alert screen)
- assets → sounds and images

---

## 🚀 How to Run
1. Run Python backend: