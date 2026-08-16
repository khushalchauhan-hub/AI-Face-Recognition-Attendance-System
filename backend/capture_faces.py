import cv2
import os

student_id = input("Enter Student ID: ")

folder = f"face_dataset/{student_id}"
os.makedirs(folder, exist_ok=True)

cap = cv2.VideoCapture(0)

count = 0

print("Press SPACE to capture, Q to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Capture Faces", frame)

    key = cv2.waitKey(1)

    if key == 32:  # SPACE
        img_path = f"{folder}/img_{count}.jpg"
        cv2.imwrite(img_path, frame)
        print(f"Saved {img_path}")
        count += 1

    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()