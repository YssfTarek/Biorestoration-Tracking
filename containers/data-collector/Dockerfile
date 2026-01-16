# Data Collector - Google Earth Engine
FROM python:3.11-slim

WORKDIR /app

# Install requirements
COPY requirements-collector.txt .
RUN pip install -r requirements-collector.txt

# Copy script
COPY data_collection.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "data_collection.py"]