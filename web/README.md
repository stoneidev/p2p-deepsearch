# Web Interface 🌐

FastAPI 기반 웹 인터페이스로 Industry Research Multi-Agent System을 사용할 수 있습니다.

## 빠른 시작 🚀

### 1. 서버 시작

```bash
# 방법 1: Python으로 직접 실행
python web/app.py

# 방법 2: uvicorn 사용
uvicorn web.app:app --reload --host 0.0.0.0 --port 8000
```

### 2. 웹 브라우저에서 접속

```
http://localhost:8000
```

## API 엔드포인트 📡

### 연구 작업 관리

#### POST /api/research
새로운 연구 작업 생성

**Request:**
```json
{
  "task": "Analyze AI trends in healthcare",
  "industry": "Healthcare AI",
  "research_depth": "deep",
  "max_iterations": 3
}
```

**Response:**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "message": "Research job created and queued for processing"
}
```

#### GET /api/research/{job_id}
작업 상태 조회

**Response:**
```json
{
  "job_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "running",
  "progress": "Conducting research...",
  "created_at": "2025-01-15T10:30:00",
  "completed_at": null,
  "result": null,
  "error": null
}
```

#### GET /api/jobs
작업 목록 조회

**Parameters:**
- `status` (optional): pending/running/completed/failed
- `limit` (default: 10): 최대 결과 수

#### DELETE /api/research/{job_id}
작업 삭제

### 보고서 다운로드

#### GET /api/report/{job_id}?format=markdown
보고서 다운로드

**Parameters:**
- `format`: markdown/pdf/docx

### 기타

#### GET /api/health
헬스 체크

#### GET /api/config
현재 설정 조회

## Python 클라이언트 예제 🐍

### 기본 사용

```python
from web.client_example import ResearchClient

# 클라이언트 초기화
client = ResearchClient("http://localhost:8000")

# 연구 작업 생성
job = client.create_research(
    task="Analyze the electric vehicle market",
    industry="Electric Vehicles",
    research_depth="deep",
    max_iterations=3
)

print(f"Job created: {job['job_id']}")

# 완료 대기
result = client.wait_for_completion(job['job_id'])

# 보고서 다운로드
client.download_report(
    job['job_id'],
    format="markdown",
    output_file="report.md"
)
```

### 고급 사용

```python
import asyncio

# 여러 작업 동시 실행
tasks = [
    ("Task 1", "Industry 1"),
    ("Task 2", "Industry 2"),
    ("Task 3", "Industry 3"),
]

jobs = []
for task, industry in tasks:
    job = client.create_research(task, industry)
    jobs.append(job['job_id'])

# 모든 작업 완료 대기
for job_id in jobs:
    result = client.wait_for_completion(job_id)
    print(f"Completed: {job_id}")
```

## cURL 예제 📡

### 연구 작업 생성

```bash
curl -X POST http://localhost:8000/api/research \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Analyze AI trends in healthcare",
    "industry": "Healthcare AI",
    "research_depth": "deep",
    "max_iterations": 3
  }'
```

### 상태 확인

```bash
curl http://localhost:8000/api/research/{job_id}
```

### 작업 목록

```bash
curl http://localhost:8000/api/jobs?limit=10
```

### 보고서 다운로드

```bash
curl -O http://localhost:8000/api/report/{job_id}?format=markdown
```

## 웹 UI 기능 🎨

### 메인 기능
- ✅ 연구 작업 생성 양식
- ✅ 실시간 상태 업데이트
- ✅ 작업 목록 자동 새로고침
- ✅ 다중 형식 보고서 다운로드
- ✅ 반응형 디자인

### UI 구성
- **헤더**: 제목 및 설명
- **연구 양식**: 작업 입력 및 설정
- **상태 박스**: 진행 상황 표시
- **작업 목록**: 최근 작업 표시

## 배포 🚀

### Docker로 배포

```bash
# 이미지 빌드
docker build -t industry-research-web .

# 컨테이너 실행
docker run -p 8000:8000 \
  -e ANTHROPIC_API_KEY=your_key \
  -e TAVILY_API_KEY=your_key \
  industry-research-web
```

### 프로덕션 배포

```bash
# Gunicorn 사용 (권장)
pip install gunicorn

gunicorn web.app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Nginx 리버스 프록시

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 보안 고려사항 🔒

### API 키 관리
- ✅ 환경 변수 사용
- ✅ .env 파일은 Git에 포함하지 않음
- ✅ 프로덕션에서는 시크릿 관리 서비스 사용

### 인증 추가 (선택사항)

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/api/research")
async def create_research(
    request: ResearchRequest,
    credentials = Depends(security)
):
    # 토큰 검증
    if not validate_token(credentials.credentials):
        raise HTTPException(status_code=401)
    # ...
```

## 모니터링 📊

### 헬스 체크

```bash
# 간단한 헬스 체크
curl http://localhost:8000/api/health

# 자동 모니터링 (cron)
*/5 * * * * curl -f http://localhost:8000/api/health || alert
```

### 로그 확인

```bash
# 서버 로그
tail -f logs/research_*.log

# 성능 로그
tail -f logs/performance.json
```

## 문제 해결 🔧

### 포트 이미 사용 중

```bash
# 다른 포트로 실행
uvicorn web.app:app --port 8001
```

### CORS 오류

```python
# app.py에서 CORS 설정 확인
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 구체적인 도메인 지정
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 연결 시간 초과

```python
# 타임아웃 증가
import uvicorn

uvicorn.run(
    "web.app:app",
    timeout_keep_alive=120
)
```

## API 문서 📚

FastAPI는 자동으로 API 문서를 생성합니다:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 성능 최적화 ⚡

### 동시 작업 수 제한

```python
from asyncio import Semaphore

# 최대 5개 동시 작업
semaphore = Semaphore(5)

async def run_research_task(job_id, task, industry):
    async with semaphore:
        # 연구 실행
        pass
```

### 캐싱 활성화

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_result(query):
    # 캐시된 결과 반환
    pass
```

## 라이센스 📄

MIT License

---

**Support:** [GitHub Issues](https://github.com/your-repo/issues)
**Documentation:** [Full Docs](https://docs.your-domain.com)