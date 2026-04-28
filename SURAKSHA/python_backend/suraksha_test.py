import cv2
import mediapipe as mp
import time
import requests
import winsound

# --- CONFIGURATION ---
PHONE_IP = "192.0.0.4" 
BASE_URL = f"http://{PHONE_IP}:5000"

# Realistic Sensitivity Constants
EAR_THRESHOLD = 0.021    # Threshold for eye closure
CONSECUTIVE_FRAMES = 20  # Must be closed for ~0.7s (prevents false alarms)
COOLDOWN_TIME = 5        # Seconds to wait after an alarm before checking again

# Variables
counter = 0
last_alarm_time = 0
alert_sent = False

# Initialize MediaPipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, min_detection_confidence=0.6)
cap = cv2.VideoCapture(0)

print("--- SRI SARADHI: SYSTEM INITIALIZING ---")
try:
    requests.get(f"{BASE_URL}/connect", timeout=2)
    print("✅ Handshake: App is Synced")
except Exception as e:
    print(f"⚠️ App not reached: {e}")

while cap.isOpened():
    success, frame = cap.read()
    if not success: break

    current_time = time.time()
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)

    # Check if we are in cooldown (stops the screen from popping up repeatedly)
    if current_time - last_alarm_time < COOLDOWN_TIME:
        cv2.putText(frame, "System Cooling...", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    elif results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # EAR Calculation for both eyes
            l_eye = face_landmarks.landmark[145].y - face_landmarks.landmark[159].y
            r_eye = face_landmarks.landmark[374].y - face_landmarks.landmark[386].y
            avg_ear = (l_eye + r_eye) / 2

            if avg_ear < EAR_THRESHOLD:
                counter += 1
                if counter >= CONSECUTIVE_FRAMES:
                    print("🚨 DROWSINESS CONFIRMED")
                    try:
                        requests.get(f"{BASE_URL}/drowsy", timeout=0.5)
                        winsound.Beep(2500, 1000)
                        last_alarm_time = current_time # Start cooldown
                        counter = 0 # Reset counter
                    except:
                        print("📡 Signal Failed")
            else:
                counter = 0

    cv2.imshow('Sri Saradhi AI Console', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()