# ML Analyzer - Random Forest Analysis
FROM python:3.11-slim

WORKDIR /app

# Install requirements
COPY requirements-ml.txt .
RUN pip install -r requirements-ml.txt

# Copy script
COPY RF_Model.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "RF_Model.py"]