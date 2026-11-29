import cv2
import requests

# Open webcam to snap a test punch photo
cap = cv2.VideoCapture(0)
print("Look at the camera and press 'p' to punch in/out.")

while True:
  ret, frame = cap.read()
  if not ret:
    break

  cv2.imshow("Test Punch - Press 'p' to Send", frame)

  key = cv2.waitKey(1) & 0xFF
  if key == ord('p'):
    _, img_encoded = cv2.imencode('.jpg', frame)
    response = requests.post(
        'http://127.0.0.1:5000/punch',
        files={'image': ('punch.jpg', img_encoded.tobytes(), 'image/jpeg')},
    )
    print('Server Response:', response.json())
    break
  elif key == ord('q'):
    break

cap.release()
cv2.destroyAllWindows()