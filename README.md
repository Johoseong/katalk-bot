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

## API 사용법

### 채팅 엔드포인트

```bash
# GET 요청
curl "http://localhost:9000/chat?query=안녕하세요"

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

### 카카오톡 메시지 전송

에이전트에게 카카오톡 메시지 전송을 요청할 수 있습니다:

```bash
curl "http://localhost:9000/chat?query=나에게 카카오톡으로 '테스트 메시지' 보내줘"
```

## 프로젝트 구조

```
katalk-bot/
├── app/
│   └── main.py           # FastAPI 앱 및 MCP 클라이언트 설정
├── venv/                 # 가상환경 (git에서 제외)
├── .env                  # 환경 변수 (git에서 제외)
├── .env.example          # 환경 변수 템플릿
├── .gitignore
├── requirements.txt      # Python 의존성
├── setup_project.sh      # 설정 스크립트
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
