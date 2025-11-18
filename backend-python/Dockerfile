# Python 3.10 환경을 가져옵니다
FROM python:3.10-slim

# 작업 폴더를 /app 으로 지정
WORKDIR /app

# requirements.txt를 먼저 복사하고 라이브러리를 설치합니다 (캐시 활용)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 나머지 모든 소스 코드를 복사합니다
COPY . .

# 8000 포트로 Uvicorn 서버를 실행합니다
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]