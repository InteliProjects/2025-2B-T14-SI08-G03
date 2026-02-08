FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose ports for API (5000) and Streamlit (8501)
EXPOSE 5000
EXPOSE 8501

CMD ["python", "metrics_api.py"]
