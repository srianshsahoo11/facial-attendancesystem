import requests
import streamlit as st

st.set_page_config(
    page_title="Store Attendance Kiosk", page_icon="📸", layout="centered"
)

st.title("🏪 Store Attendance Kiosk")
st.write(
    "Position your face in front of the camera and click **Take Photo** to"
    " punch in or out."
)

camera_image = st.camera_input("Take a photo for attendance")

if camera_image is not None:
  with st.spinner("Verifying face and logging attendance..."):
    try:
      files = {
          "image": ("punch.jpg", camera_image.getvalue(), "image/jpeg")
      }
      response = requests.post("http://127.0.0.1:5000/punch", files=files)

      res_data = response.json()

      if response.status_code == 200:
        st.success(f"✅ {res_data.get('message')}")
        st.info(
            f"**Shift:** {res_data.get('shift')}  \n**Timestamp:**"
            f" {res_data.get('timestamp')}"
        )
      else:
        st.error(f"❌ Verification Failed: {res_data.get('message')}")

    except requests.exceptions.ConnectionError:
      st.error(
          "⚠️ Could not connect to the backend server. Make sure `app.py` is"
          " running!"
      )
    except Exception as e:
      st.error(f"An unexpected error occurred: {e}")