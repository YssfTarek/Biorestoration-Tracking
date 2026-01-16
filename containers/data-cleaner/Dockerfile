# Data Cleaner - simple and functional
FROM python:3.11-slim

WORKDIR /app

# Install requirements
COPY requirements-base.txt .
RUN pip install -r requirements-base.txt

# Copy script
COPY clean_up.py .

ENV PYTHONUNBUFFERED=1

CMD ["python", "clean_up.py"]