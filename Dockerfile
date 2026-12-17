FROM python:3.12-slim
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY engine/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt fastapi==0.115.14 uvicorn==0.34.3 "psycopg[binary]==3.2.9" apscheduler==3.11.0
RUN mkdir /models && chown 10001 /models
USER 10001
CMD ["python","worker.py"]
