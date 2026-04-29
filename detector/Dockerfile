FROM python:3.10-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir requests python-dotenv

CMD ["python", "test_detector.py"]
