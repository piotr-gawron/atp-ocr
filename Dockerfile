FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ENV TORCH_DEVICE=cpu

# Pre-download surya models into the image
RUN python -c "\
from surya.foundation import FoundationPredictor; \
from surya.detection import DetectionPredictor; \
from surya.recognition import RecognitionPredictor; \
f = FoundationPredictor(); \
DetectionPredictor(); \
RecognitionPredictor(f)"

COPY . .

RUN mkdir -p /app/logs

RUN apt-get update
RUN apt-get install -y procps

EXPOSE 8000

CMD ["python", "api.py"]
