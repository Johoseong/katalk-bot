# KakaoTalk Bot with LangChain & MCP

LangChain과 FastAPI를 활용한 카카오톡 메시지 봇 서버입니다. MCP (Model Context Protocol)를 통해 카카오톡 API와 연동됩니다.

## 주요 기능

- Claude AI 기반 대화형 에이전트
- 카카오톡 메시지 전송
- MCP를 통한 카카오톡 API 연동
- FastAPI 기반 REST API

## 필수 요구사항

- Python 3.10+
- [kakao-bot-mcp-server](https://github.com/inspirit941/kakao-bot-mcp-server)
- Kakao Developers 앱 (API 키 필요)
- Anthropic API 키

## 설치 방법

### 1. 저장소 클론

```bash
git clone <your-repo-url>
cd katalk-bot
```

### 2. 가상환경 생성 및 활성화

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

`.env.example` 파일을 `.env`로 복사하고 실제 값을 입력하세요:

```bash
cp .env.example .env
```

`.env` 파일을 열어 다음 값들을 설정하세요:

```env
# API Keys
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Server Config
HOST=0.0.0.0
PORT=9000
DEBUG=True

# Database
DATABASE_URL=sqlite:///./kakao_bot.db

# MCP Server Config
KAKAO_MCP_SERVER_PATH=/path/to/kakao-bot-mcp-server
```

### 5. Kakao MCP Server 설정

1. [kakao-bot-mcp-server](https://github.com/inspirit941/kakao-bot-mcp-server) 저장소를 클론합니다
2. 해당 저장소의 README를 따라 설정을 완료합니다
3. `.env` 파일의 `KAKAO_MCP_SERVER_PATH`에 절대 경로를 입력합니다

### 6. Kakao Developers 앱 설정

1. [Kakao Developers](https://developers.kakao.com/)에 로그인
2. 앱 생성 또는 기존 앱 선택
3. **Kakao 로그인** > **동의 항목**에서 다음 권한 활성화:
   - 닉네임
   - 프로필 이미지
   - 이메일
   - **메시지 전송** (필수)
4. **Kakao 로그인** > **Redirect URI** 설정:
   - `http://localhost:8000/code` 추가

## 실행 방법

```bash
uvicorn main:app --reload --port=9000
```

또는 설정 스크립트 사용:

```bash
./setup_project.sh
```

서버가 실행되면 `http://localhost:9000`에서 접근 가능합니다.

## Render로 배포하기

### 배포 준비

이 프로젝트는 Render에 배포할 수 있도록 설정되어 있습니다. 배포 시 MCP 서버가 자동으로 클론되고 설정됩니다.

### 배포 방법

#### 1. Render 계정 준비

1. [Render](https://render.com/)에 가입 또는 로그인
2. 대시보드에서 "New +" 클릭 > "Web Service" 선택

#### 2. GitHub 저장소 연결

1. GitHub 저장소 연결 (이 저장소 선택)
2. 다음 설정 확인:
   - **Name**: `katalk-bot` (원하는 이름)
   - **Runtime**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

#### 3. 환경 변수 설정

Render 대시보드에서 다음 환경 변수를 추가하세요:

**필수 환경 변수:**
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
OPENAI_API_KEY=your_openai_api_key_here (선택사항)
KAKAO_MCP_SERVER_PATH=./kakao-bot-mcp-server
DEBUG=False
```

**자동 설정되는 변수:**
- `PORT`: Render가 자동으로 설정
- `PYTHON_VERSION`: render.yaml에서 3.10.0으로 설정됨

#### 4. 배포 시작

1. "Create Web Service" 클릭
2. 빌드 로그를 확인하며 대기
3. 배포 완료 후 제공되는 URL로 접근

#### 5. Kakao Developers 설정 업데이트

배포 후 Kakao Developers에서 Redirect URI를 추가해야 합니다:

1. [Kakao Developers](https://developers.kakao.com/) 로그인
2. 앱 선택 > **Kakao 로그인** > **Redirect URI**
3. Render에서 제공한 URL 추가:
   ```
   https://your-app-name.onrender.com/code
   ```

### render.yaml을 사용한 자동 배포

프로젝트 루트의 `render.yaml` 파일로 자동 배포 설정:

1. Render 대시보드에서 "New +" > "Blueprint"
2. GitHub 저장소 연결
3. `render.yaml` 자동 감지 및 적용
4. 환경 변수만 입력하면 배포 완료

### 배포 후 확인

```bash
# 배포된 API 테스트
curl -X POST "https://your-app-name.onrender.com/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "안녕하세요"}'
```

### 주의사항

1. **무료 플랜 제한:**
   - 15분간 요청이 없으면 서버 sleep
   - 첫 요청 시 cold start (30초~1분 소요)
   - 월 750시간 무료

2. **OAuth 인증 문제:**
   - 배포 후 처음 카카오톡 메시지 전송 시도 시 OAuth 인증 필요
   - 로컬에서 인증한 토큰은 배포 환경에서 사용 불가
   - Render 환경에서 별도 인증 필요 (현재 MCP 서버 구조상 제한 있음)

3. **데이터베이스:**
   - SQLite는 휘발성 스토리지 사용
   - 재배포 시 데이터 손실 가능
   - 프로덕션에서는 PostgreSQL 권장

### 업그레이드 옵션

무료 플랜의 제한이 있다면 유료 플랜 고려:
- **Starter Plan ($7/month)**: Sleep 없음, 더 많은 리소스
- **Standard Plan ($25/month)**: 더 많은 CPU/메모리

## API 사용법

### 채팅 엔드포인트

**Endpoint:** `POST /chat`

**Request Body:**
```json
{
  "query": "안녕하세요"
}
```

**cURL 예시:**
```bash
# POST 요청
curl -X POST "http://localhost:9000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "안녕하세요"}'

# 응답 예시
{
  "messages": [
    {
      "role": "user",
      "content": "안녕하세요"
    },
    {
      "role": "assistant",
      "content": "안녕하세요! 무엇을 도와드릴까요?"
    }
  ]
}
```

**Python 예시:**
```python
import requests

response = requests.post(
    "http://localhost:9000/chat",
    json={"query": "안녕하세요"}
)
print(response.json())
```

**JavaScript 예시:**
```javascript
fetch('http://localhost:9000/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: '안녕하세요'
  })
})
.then(res => res.json())
.then(data => console.log(data));
```

### 카카오톡 메시지 전송

에이전트에게 카카오톡 메시지 전송을 요청할 수 있습니다:

```bash
curl -X POST "http://localhost:9000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "나에게 카카오톡으로 '\''테스트 메시지'\'' 보내줘"}'
```

## 프로젝트 구조

```
katalk-bot/
├── app/
│   └── main.py                  # FastAPI 앱 및 MCP 클라이언트 설정
├── venv/                        # 가상환경 (git에서 제외)
├── kakao-bot-mcp-server/        # MCP 서버 (배포 시 자동 클론, git에서 제외)
├── .env                         # 환경 변수 (git에서 제외)
├── .env.example                 # 환경 변수 템플릿
├── .gitignore
├── build.sh                     # Render 빌드 스크립트
├── render.yaml                  # Render 배포 설정
├── requirements.txt             # Python 의존성
├── setup_project.sh             # 로컬 설정 스크립트
└── README.md
```

## 문제 해결

### OAuth 권한 오류

에러 메시지: `"insufficient scopes"`, `"required_scopes":["talk_message"]`

**해결 방법:**
1. Kakao Developers 콘솔에서 "메시지 전송" 권한을 활성화했는지 확인
2. 기존 OAuth 토큰 삭제:
   ```bash
   rm /path/to/kakao-bot-mcp-server/.oauth2.*.json
   ```
3. 서버 재시작 후 재인증

### 포트 충돌 (Address already in use)

**해결 방법:**
```bash
# 포트 9000 사용 중인 프로세스 확인
lsof -i :9000

# 프로세스 종료
kill -9 <PID>
```

### MCP 서버 연결 실패

**확인 사항:**
1. `KAKAO_MCP_SERVER_PATH` 환경 변수가 올바르게 설정되었는지 확인
2. MCP 서버 디렉토리에 `uv` 패키지 매니저가 설치되어 있는지 확인
3. MCP 서버의 `.accounts.json` 파일이 올바르게 설정되어 있는지 확인

## 보안 주의사항

- `.env` 파일은 절대 Git에 커밋하지 마세요
- API 키가 노출되었다면 즉시 재발급하세요
- 프로덕션 환경에서는 `DEBUG=False`로 설정하세요

## 라이선스

MIT License

## 참고 자료

- [LangChain Documentation](https://python.langchain.com/)
- [Kakao Developers](https://developers.kakao.com/)
- [MCP (Model Context Protocol)](https://modelcontextprotocol.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
