FROM python:3.10-slim

WORKDIR /app

# Install system dependencies required for dlib, face_recognition, and OpenCV
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libx11-6 \
    libgl1 \
    libglib2.0-0 \
    libjpeg-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

EXPOSE 8501

# Run Streamlit with correct network binding
CMD streamlit run app_ui.py --server.address=0.0.0.0
