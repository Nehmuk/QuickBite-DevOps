FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY src/common /app/common
COPY src/notification-service /app/service
RUN pip install --no-cache-dir -r /app/service/requirements.txt \
    && useradd --create-home --uid 10001 appuser
USER 10001
EXPOSE 8011
CMD ["uvicorn", "service.main:app", "--host", "0.0.0.0", "--port", "8011"]
