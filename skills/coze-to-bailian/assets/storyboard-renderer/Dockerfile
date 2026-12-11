FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-noto-cjk ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY renderer.py .
RUN useradd -u 10001 -m renderer && mkdir /data && chown renderer:renderer /data
USER renderer
ENV RENDER_DATA_DIR=/data PORT=8099 PYTHONUNBUFFERED=1
EXPOSE 8099
CMD ["python", "renderer.py"]
