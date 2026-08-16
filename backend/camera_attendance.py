import cv2
import requests

API_URL = "http://127.0.0.1:5000/api/attendance/mark/face"

cap = cv2.VideoCapture(0)

print("Press SPACE to capture | Press Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Camera Attendance", frame)

    key = cv2.waitKey(1)

    if key == 32:  # SPACE
        print("📸 Capturing...")

        img_path = "temp_face.jpg"
        cv2.imwrite(img_path, frame)

        with open(img_path, "rb") as f:
            files = {"image": f}
            response = requests.post(API_URL, files=files)

        print("Response:", response.json())

    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()