FROM python:3.10-slim

WORKDIR /app

# Install system dependencies required by dlib and OpenCV
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libx11-6 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

EXPOSE 8501

# Run Streamlit using shell form so $PORT expands properly
CMD streamlit run app_ui.py --server.port=$PORT --server.address=0.0.0.0
