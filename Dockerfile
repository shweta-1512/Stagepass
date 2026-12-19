FROM node:24-slim AS web
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY frontend frontend
RUN npm run build

FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DEBUG=0
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY core core
COPY frontend/index.html frontend/index.html
COPY static/style.css static/style.css
COPY --from=web /app/static/app.js static/app.js
COPY manage.py seed.py ./
RUN SECRET_KEY=build-only EMAIL_HOST=build.invalid python manage.py collectstatic --noinput
CMD ["sh","-c","exec gunicorn core.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 60"]
