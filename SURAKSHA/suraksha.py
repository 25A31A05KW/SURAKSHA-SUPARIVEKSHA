import cv2
import mediapipe as mp
import numpy as np
import winsound
import bluetooth
import time
import requests
import threading
import socket # Added for Mobile Alert
from flask import Flask, jsonify

# ==========================================
# CONFIGURATION
# ==========================================
MOBILE_IP = "192.168.29.91"  # Put your phone's Hotspot IP here
PORT = 5000

# ==========================================
# FLASK SERVER (LIVE STATUS SHARE)
# ==========================================
app = Flask(__name__)
status_data = {"state": "SAFE"}

@app.route("/status")
def status():
    return jsonify(status_data)

@app.route("/safe")
def safe():
    status_data["state"] = "SAFE"
    return jsonify(status_data)

@app.route("/drowsy")
def drowsy():
    status_data["state"] = "DROWSY"
    return jsonify(status_data)

def run_server():
    print("Flask running on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False, threaded=True)

# ==========================================
# NEW: MOBILE ALERT FUNCTION
# ==========================================
def send_mobile_alert():
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(0.5) 
        client.connect((MOBILE_IP, PORT))
        client.sendall(b"DROWSY\n")
        client.close()
    except:
        pass 

# ==========================================
# BLUETOOTH SETUP (YOUR ORIGINAL)
# ==========================================
def setup_bluetooth():
    try:
        server_sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
        server_sock.bind(("", bluetooth.PORT_ANY))
        server_sock.listen(1)
        uuid = "00001101-0000-1000-8000-00805F9B34FB"
        bluetooth.advertise_service(server_sock, "SURAKSHA_AI", service_id=uuid,
                                    service_classes=[uuid, bluetooth.SERIAL_PORT_CLASS],
                                    profiles=[bluetooth.SERIAL_PORT_PROFILE])
        print("Waiting for Bluetooth connection...")
        client_sock, client_info = server_sock.accept()
        print(f"Bluetooth Connected: {client_info}")
        return client_sock, server_sock
    except:
        print("Bluetooth OFF")
        return None, None

# ==========================================
# EAR FUNCTION (YOUR ORIGINAL)
# ==========================================
def get_ear(landmarks, eye_indices):
    p = [np.array([landmarks[i].x, landmarks[i].y]) for i in eye_indices]
    v1 = np.linalg.norm(p[1] - p[5])
    v2 = np.linalg.norm(p[2] - p[4])
    h = np.linalg.norm(p[0] - p[3])
    return (v1 + v2) / (2.0 * h)

# ==========================================
# HEAD DOWN FILTER (YOUR ORIGINAL)
# ==========================================
def is_head_down(landmarks):
    nose_y = landmarks[1].y
    chin_y = landmarks[152].y
    return (chin_y - nose_y) > 0.38

# ==========================================
# MAIN SYSTEM (YOUR ORIGINAL LOGIC)
# ==========================================
def run_suraksha():
    client, server = setup_bluetooth()

    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)
    mp_drawing = mp.solutions.drawing_utils
    mp_styles = mp.solutions.drawing_styles

    EAR_THRESHOLD = 0.20
    CLOSED_LIMIT = 8
    ALERT_HOLD_TIME = 0.5

    frame_counter = 0
    drowsy_start_time = None
    alert_active = False

    print("Opening Camera...")
    cap = cv2.VideoCapture(0)

    while True:
        success, frame = cap.read()
        if not success: break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                mp_drawing.draw_landmarks(frame, face_landmarks, mp_face_mesh.FACEMESH_TESSELATION,
                                          None, mp_styles.get_default_face_mesh_tesselation_style())
                landmarks = face_landmarks.landmark
                left_ear = get_ear(landmarks, [362, 385, 387, 263, 373, 380])
                right_ear = get_ear(landmarks, [33, 160, 158, 133, 153, 144])
                avg_ear = (left_ear + right_ear) / 2.0
                head_down = is_head_down(landmarks)

                cv2.putText(frame, f"EAR: {avg_ear:.3f}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

                if avg_ear < EAR_THRESHOLD and not head_down:
                    frame_counter += 1
                    if frame_counter >= CLOSED_LIMIT:
                        if drowsy_start_time is None:
                            drowsy_start_time = time.time()
                        if time.time() - drowsy_start_time >= ALERT_HOLD_TIME:
                            # TRIGGER MOBILE ALERT HERE
                            if not alert_active:
                                threading.Thread(target=send_mobile_alert).start()
                            alert_active = True
                            status_data["state"] = "DROWSY"
                else:
                    frame_counter = 0
                    drowsy_start_time = None
                    alert_active = False
                    status_data["state"] = "SAFE"

        if alert_active:
            cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 5)
            cv2.putText(frame, "DROWSY", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 255), 4)
            winsound.Beep(2500, 400)
            if client:
                try: client.send("ALERT:DROWSY\n")
                except: client = None

        cv2.imshow("SURAKSHA AI", frame)
        if cv2.waitKey(1) & 0xFF == 27: break

    if client: client.close()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_server, daemon=True)
    flask_thread.start()
    time.sleep(2)
    run_suraksha()