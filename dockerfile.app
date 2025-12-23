FROM python:3.10-slim-buster AS builder

WORKDIR /app_build

COPY ./app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.10-slim-buster

# WORKDIR /app일 때 app패키지를 인식하지 못하는 문제가 생긴다
# 왜파이썬이 모듈을 검색하는 방식과 Docker 컨테이너의 파일 시스템 및 Uvicorn의 로딩 방식이 서로 엇박자를 내기 때문
WORKDIR /

COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# COPY ./app ./app
COPY ./app /app

ENV PYTHONPATH=/app

EXPOSE 8000

CMD [ "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
