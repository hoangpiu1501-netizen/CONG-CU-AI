FROM python:3.12-slim
WORKDIR /app
COPY requirements-lock.txt .
RUN pip install --no-cache-dir -r requirements-lock.txt
COPY app app
COPY web web
COPY data data
COPY scripts scripts
RUN useradd -m appuser && mkdir -p runtime && chown -R appuser:appuser /app
USER appuser
ENV APP_DB=/app/runtime/vanthu.sqlite3
EXPOSE 8000
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
