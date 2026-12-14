FROM python:3.9-slim 
WORKDIR /app
RUN apt-get update && apt-get install -y  --no-install-recommends \
    gcc \
    default-libmysqlclient-dev \
    libmariadb-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*
COPY requirments.txt .
RUN pip install -r requirments.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
