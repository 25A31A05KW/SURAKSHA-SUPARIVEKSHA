import cv2

# Initialize the webcam
cap = cv2.VideoCapture(0)

print("Press 'q' to close the camera window")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Display the video feed
    cv2.imshow('Hackathon Prototype - Cam Test', frame)

    # Break loop on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
