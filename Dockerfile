FROM python:3.12-alpine AS renderer
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && mkdir -p /state && chown 10001:10001 /state
COPY app.py render-cinematic.py build-local-artwork.py ./
COPY banners/ banners/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8080
CMD ["python", "/app/app.py"]

FROM node:22-alpine AS poller
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts && mkdir -p /state && chown 10001:10001 /state
COPY poller.mjs .
USER 10001:10001
CMD ["node", "/app/poller.mjs"]
