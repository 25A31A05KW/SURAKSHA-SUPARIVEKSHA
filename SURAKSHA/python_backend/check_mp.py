import mediapipe as mp

try:
    # This is the line that was failing
    test_mesh = mp.solutions.face_mesh
    print("--- SUCCESS: MediaPipe is fixed! ---")
except AttributeError:
    print("--- FAILED: Still seeing the error. ---")