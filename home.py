import streamlit as st

st.set_page_config(page_title="Office Attendance Portal", page_icon="🏢", layout="centered")

st.title("🏢 Office Biometric & Attendance Portal")
st.write("Welcome! Please select the section you want to access from the sidebar on the left:")

st.markdown("""
- **📸 Biometric Kiosk:** For employees to punch in and out using facial recognition.
- **🛠️ Admin Dashboard:** For managers to view live logs, daily reports, and manage employee accounts.
""")