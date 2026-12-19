FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[redis]"
ENV BUMBLE_DB_PATH=/data/bumble.db
VOLUME ["/data"]
EXPOSE 8000
CMD ["uvicorn", "bumble.api:app", "--host", "0.0.0.0", "--port", "8000"]
