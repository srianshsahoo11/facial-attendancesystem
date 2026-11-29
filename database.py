import json
import sqlite3
import cv2
import face_recognition

def register_user(name, role):
    video_capture = cv2.VideoCapture(0)
    print(f"Preparing camera for {name}... Look at the camera and press 's' to snap your photo.")

    face_encoding = None

    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Error: Could not read frame from webcam.")
            break

        cv2.imshow("Register User - Press 's' to Save", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(rgb_frame)

            if len(encodings) > 0:
                face_encoding = encodings[0]
                print("Face successfully detected and captured!")
                break
            else:
                print("No face detected clearly. Please adjust position and press 's' again.")

        elif key == ord('q'):
            print("Registration cancelled.")
            break

    video_capture.release()
    cv2.destroyAllWindows()

    if face_encoding is not None:
        conn = sqlite3.connect('attendance.db')
        cursor = conn.cursor()

        cursor.execute("INSERT INTO users (name, role) VALUES (?, ?)", (name, role))
        user_id = cursor.lastrowid

        encoding_json = json.dumps(face_encoding.tolist())
        cursor.execute("INSERT INTO facial_data (user_id, encoding) VALUES (?, ?)", (user_id, encoding_json))

        conn.commit()
        conn.close()
        print(f"Successfully registered {name} into the database!")

if __name__ == '__main__':
    user_name = input("Enter user's full name: ")
    user_role = input("Enter user's role (e.g., Employee / Student): ")
    register_user(user_name, user_role)