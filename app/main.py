import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient


load_dotenv()

# 환경 변수 로드 및 검증
KAKAO_MCP_SERVER_PATH = os.getenv("KAKAO_MCP_SERVER_PATH")
if not KAKAO_MCP_SERVER_PATH:
    raise ValueError("KAKAO_MCP_SERVER_PATH environment variable is required")

# 전역 변수
mcp_client = None
agent = None


# Request/Response 모델
class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="사용자의 채팅 메시지")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "안녕하세요!"
            }
        }


@asynccontextmanager
async def lifespan(app: FastAPI):
    global mcp_client, agent

    # MCP 클라이언트 설정
    mcp_client = MultiServerMCPClient({
        "kakao": {
            "command": "uv",
            "args": ["--directory", KAKAO_MCP_SERVER_PATH, "run", "mcp-kakao"],
            "transport": "stdio",
        }
    })

    # MCP Tools 로드
    tools = await mcp_client.get_tools()

    # Agent 생성
    agent = create_agent(
        model="claude-haiku-4-5-20251001",
        tools=tools,
        system_prompt="너는 메신저인 카카오톡의 대화 내용을 요약해주고 맥락에 맞는 답변을 주는 유용한 agent야. 카카오톡 메시지를 보낼 때는 __email_address__에 사용자의 카카오 이메일을 사용해.",
    )

    yield

    # 종료 시 연결 해제
    await mcp_client.disconnect()

app = FastAPI(lifespan=lifespan)


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    채팅 메시지를 처리하는 엔드포인트

    Args:
        request: ChatRequest 모델 (query 포함)

    Returns:
        agent의 응답 메시지
    """
    response = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": request.query
            }
        ]
    })
    return response