FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libx11-6 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

# Let Streamlit automatically pick up $PORT from Railway without manual flag expansion errors
CMD sh -c "streamlit run app_ui.py --server.address=0.0.0.0 --server.port=${PORT:-8501}"
