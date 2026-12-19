FROM python:3.12-slim
ARG APP_VERSION=v1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ./
COPY static ./static
COPY tools ./tools
RUN printf '%s\n' "$APP_VERSION" > VERSION && useradd --uid 10001 --create-home gallery && mkdir /data && chown gallery:gallery /data
USER 10001
ENV HOST=0.0.0.0 PORT=8080 STORAGE_MODE=stateless DATA_DIR=/data
EXPOSE 8080
CMD ["python", "app.py"]
