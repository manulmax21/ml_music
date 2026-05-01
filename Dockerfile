FROM python:3.10

# системные зависимости
RUN apt-get update && apt-get install -y ffmpeg curl

# node нормальной версии (важно для vite)
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && \
    apt-get install -y nodejs

WORKDIR /app

# =====================
# BACKEND (В КОРНЕ)
# =====================
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .

# =====================
# FRONTEND BUILD
# =====================
WORKDIR /app/frontend

RUN npm install
RUN npm run build

# =====================
# STATIC DIST PATH
# =====================
WORKDIR /app

RUN mkdir -p /app/frontend_dist && cp -r /app/frontend/dist/* /app/frontend_dist/

ENV FRONTEND_DIST=/app/frontend_dist

# =====================
# START
# =====================
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]