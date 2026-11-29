from datetime import datetime
import json
import sqlite3
import cv2
import face_recognition
from flask import Flask, jsonify, request
import numpy as np

app = Flask(__name__)


def get_current_shift():
  now = datetime.now()
  current_time = now.time()

  # Shift 1: 09:00 AM to 02:00 PM
  shift1_start = datetime.strptime("09:00", "%H:%M").time()
  shift1_end = datetime.strptime("14:00", "%H:%M").time()

  # Shift 2: 05:30 PM to 09:00 PM
  shift2_start = datetime.strptime("17:30", "%H:%M").time()
  shift2_end = datetime.strptime("21:00", "%H:%M").time()

  if shift1_start <= current_time <= shift1_end:
    return "Shift 1 (9 AM - 2 PM)"
  elif shift2_start <= current_time <= shift2_end:
    return "Shift 2 (5:30 PM - 9 PM)"
  else:
    return "Outside Shift Hours"


@app.route("/punch", methods=["POST"])
def punch():
  if "image" not in request.files:
    return jsonify({"error": "No image uploaded"}), 400

  image_file = request.files["image"]
  image_bytes = image_file.read()

  # Convert image bytes to OpenCV frame
  nparr = np.frombuffer(image_bytes, np.uint8)
  frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

  rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
  face_encodings = face_recognition.face_encodings(rgb_frame)

  if len(face_encodings) == 0:
    return jsonify({"status": "failed", "message": "No face detected"}), 400

  unknown_encoding = face_encodings[0]

  # Load registered users from database
  conn = sqlite3.connect("attendance.db")
  cursor = conn.cursor()

  cursor.execute("""
        SELECT users.id, users.name, facial_data.encoding 
        FROM users 
        JOIN facial_data ON users.id = facial_data.user_id
    """)
  records = cursor.fetchall()

  matched_user_id = None
  matched_user_name = "Unknown"

  for row in records:
    user_id, name, encoding_json = row
    known_encoding = np.array(json.loads(encoding_json))

    # Compare faces (tolerance 0.6 is standard)
    results = face_recognition.compare_faces(
        [known_encoding], unknown_encoding, tolerance=0.6
    )

    if results[0]:
      matched_user_id = user_id
      matched_user_name = name
      break

  if matched_user_id is None:
    conn.close()
    return jsonify({"status": "failed", "message": "Face not recognized"}), 401

  # Determine shift and timestamp
  current_shift = get_current_shift()
  timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  status = "Present"

  # Log attendance
  cursor.execute(
      """
        INSERT INTO attendance (user_id, timestamp, status, shift) 
        VALUES (?, ?, ?, ?)
    """,
      (matched_user_id, timestamp, status, current_shift),
  )

  conn.commit()
  conn.close()

  return jsonify({
      "status": "success",
      "message": f"Welcome, {matched_user_name}!",
      "shift": current_shift,
      "timestamp": timestamp,
  })


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000, debug=True)