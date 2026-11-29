import datetime
import os
import sqlite3
import cv2
import face_recognition
import numpy as np
import streamlit as st

# --- DATABASE SETUP ---
DB_FILE = "attendance.db"


def init_db():
  conn = sqlite3.connect(DB_FILE)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL
        )
    """)
  conn.commit()
  conn.close()


init_db()


def log_attendance(name):
  conn = sqlite3.connect(DB_FILE)
  cursor = conn.cursor()
  now = datetime.datetime.now()
  date_str = now.strftime("%Y-%m-%d")
  time_str = now.strftime("%H:%M:%S")

  # Check if already punched in today
  cursor.execute(
      "SELECT * FROM attendance WHERE name = ? AND date = ?", (name, date_str)
  )
  existing = cursor.fetchone()

  if not existing:
    cursor.execute(
        "INSERT INTO attendance (name, date, time) VALUES (?, ?, ?)",
        (name, date_str, time_str),
    )
    conn.commit()
    conn.close()
    return True
  conn.close()
  return False


# --- STREAMLIT UI ---
st.set_page_config(
    page_title="Facial Attendance System", page_icon="📸", layout="centered"
)

st.title("📸 AI Facial Recognition Attendance")
st.write(
    "Welcome! Take a photo using your camera or upload an image to mark your"
    " attendance."
)

# Navigation sidebar
menu = ["Mark Attendance", "Admin Dashboard", "Register New Face"]
choice = st.sidebar.selectbox("Navigation", menu)

# --- SECTION 1: MARK ATTENDANCE ---
if choice == "Mark Attendance":
  st.subheader("Biometric Kiosk")

  # Load known faces from dataset folder
  KNOWN_FACES_DIR = "dataset"
  os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

  known_encodings = []
  known_names = []

  for filename in os.listdir(KNOWN_FACES_DIR):
    if filename.endswith((".jpg", ".jpeg", ".png")):
      path = os.path.join(KNOWN_FACES_DIR, filename)
      image = face_recognition.load_image_file(path)
      encodings = face_recognition.face_encodings(image)
      if encodings:
        known_encodings.append(encodings[0])
        # Use filename without extension as person's name
        name = os.path.splitext(filename)[0]
        known_names.append(name)

  # Camera input
  camera_image = st.camera_input("Capture your face")

  if camera_image is not None:
    # Convert the file to an OpenCV image
    bytes_data = camera_image.getvalue()
    np_image = np.frombuffer(bytes_data, np.uint8)
    frame = cv2.imdecode(np_image, cv2.IMREAD_COLOR)

    # Find faces in the captured frame
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    if not face_encodings:
      st.warning(
          "No face detected clearly. Please try again with better lighting!"
      )
    else:
      match_found = False
      for face_encoding in face_encodings:
        if known_encodings:
          matches = face_recognition.compare_faces(
              known_encodings, face_encoding, tolerance=0.5
          )
          face_distances = face_recognition.face_distance(
              known_encodings, face_encoding
          )

          if True in matches:
            best_match_index = np.argmin(face_distances)
            name = known_names[best_match_index]

            success = log_attendance(name)
            if success:
              st.success(
                  f"✅ Attendance Marked Successfully for **{name}**!"
              )
            else:
              st.info(f"ℹ️ **{name}**, you have already marked attendance today!")
            match_found = True
            break

        if not match_found:
          st.error(
              "❌ Face not recognized. Please register your face first using"
              " the sidebar."
          )

# --- SECTION 2: ADMIN DASHBOARD ---
elif choice == "Admin Dashboard":
  st.subheader("📊 Attendance Records")

  conn = sqlite3.connect(DB_FILE)
  cursor = conn.cursor()
  cursor.execute("SELECT id, name, date, time FROM attendance ORDER BY id DESC")
  rows = cursor.fetchall()
  conn.close()

  if rows:
    st.table(
        [
            {"ID": r[0], "Name": r[1], "Date": r[2], "Time": r[3]}
            for r in rows
        ]
    )
  else:
    st.info("No attendance records found yet.")

# --- SECTION 3: REGISTER NEW FACE ---
elif choice == "Register New Face":
  st.subheader("👤 Register a New User")

  new_name = st.text_input("Enter Full Name")
  reg_image = st.camera_input("Capture Reference Photo for Registration")

  if st.button("Save User") and new_name and reg_image:
    KNOWN_FACES_DIR = "dataset"
    os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

    file_path = os.path.join(KNOWN_FACES_DIR, f"{new_name.strip()}.jpg")
    with open(file_path, "wb") as f:
      f.write(reg_image.getbuffer())

    st.success(f"Successfully registered **{new_name}**! You can now clock in.")
