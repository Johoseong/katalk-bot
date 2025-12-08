import os
from contextlib import asynccontextmanager
from typing import Optional, List
from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.tools import tool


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


# Mock 카카오톡 대화 이력 데이터
MOCK_CHAT_HISTORY = [
    {
        "date": "2025-12-07",
        "sender": "나",
        "message": "살거: 우유, 토마토, 빵"
    },
    {
        "date": "2025-12-08",
        "sender": "친구A",
        "message": "수요일 점심 약속 괜찮아?"
    },
    {
        "date": "2025-12-08",
        "sender": "나",
        "message": "응 좋아! 12시에 강남역에서 보자"
    },
    {
        "date": "2025-12-09",
        "sender": "회사 단톡방",
        "message": "목요일 저녁 회식 있습니다. 참석 여부 댓글 부탁드려요!"
    },
    {
        "date": "2025-12-09",
        "sender": "나",
        "message": "참석합니다!"
    },
    {
        "date": "2025-12-09",
        "sender": "가족 단톡방",
        "message": "일본 여행 계획 짜기 - 3월 첫째주 어때?"
    },
    {
        "date": "2025-12-09",
        "sender": "엄마",
        "message": "좋아요! 오사카 가고 싶어요"
    }
]


# Custom Tool: 카카오톡 대화 이력 조회
@tool
def get_kakao_chat_history(days: Optional[int] = 7) -> str:
    """
    최근 카카오톡 대화 이력을 조회합니다.

    Args:
        days: 조회할 최근 일수 (기본값: 7일)

    Returns:
        대화 이력을 포맷팅한 문자열
    """
    # Mock 데이터를 포맷팅하여 반환
    result = f"=== 최근 {days}일간 카카오톡 대화 이력 ===\n\n"

    for chat in MOCK_CHAT_HISTORY:
        result += f"[{chat['date']}] {chat['sender']}: {chat['message']}\n"

    result += f"\n총 {len(MOCK_CHAT_HISTORY)}개의 메시지"
    return result


# Custom Tool: 주요 일정 추출
@tool
def extract_important_schedules() -> str:
    """
    카카오톡 대화에서 중요한 일정을 추출합니다.

    Returns:
        추출된 일정 목록
    """
    # 일정 관련 키워드가 포함된 메시지 필터링
    schedule_keywords = ["약속", "회식", "여행", "계획"]
    schedules = []

    for chat in MOCK_CHAT_HISTORY:
        if any(keyword in chat['message'] for keyword in schedule_keywords):
            schedules.append(f"- {chat['date']}: {chat['message']}")

    if schedules:
        return "=== 중요 일정 ===\n\n" + "\n".join(schedules)
    else:
        return "중요한 일정이 없습니다."


# Custom Tool: 할 일 목록 추출
@tool
def extract_todo_list() -> str:
    """
    카카오톡 대화에서 할 일(TODO) 목록을 추출합니다.

    Returns:
        할 일 목록
    """
    # TODO 관련 키워드 필터링
    todo_keywords = ["살거", "사야", "해야", "하기"]
    todos = []

    for chat in MOCK_CHAT_HISTORY:
        if any(keyword in chat['message'] for keyword in todo_keywords):
            todos.append(f"- {chat['message']}")

    if todos:
        return "=== 할 일 목록 ===\n\n" + "\n".join(todos)
    else:
        return "할 일 목록이 없습니다."


@asynccontextmanager
async def lifespan(app: FastAPI):
    global mcp_client, agent

    # Custom Tools (Mock)
    custom_tools = [
        get_kakao_chat_history,
        extract_important_schedules,
        extract_todo_list
    ]

    try:
        # MCP 클라이언트 설정 (선택적)
        mcp_client = MultiServerMCPClient({
            "kakao": {
                "command": "uv",
                "args": ["--directory", KAKAO_MCP_SERVER_PATH, "run", "mcp-kakao"],
                "transport": "stdio",
            }
        })

        # MCP Tools 로드
        mcp_tools = await mcp_client.get_tools()

        # MCP Tools + Custom Tools 결합
        all_tools = mcp_tools + custom_tools
    except Exception as e:
        print(f"MCP 서버 연결 실패, Custom Tools만 사용합니다: {e}")
        # MCP 연결 실패 시 Custom Tools만 사용
        all_tools = custom_tools

    # Agent 생성
    agent = create_agent(
        model="claude-haiku-4-5-20251001",
        tools=all_tools,
        system_prompt="""너는 카카오톡 대화 내용을 분석하고 요약해주는 유용한 agent야.

사용 가능한 기능:
1. get_kakao_chat_history: 최근 카카오톡 대화 이력 조회
2. extract_important_schedules: 대화에서 중요한 일정 추출
3. extract_todo_list: 대화에서 할 일 목록 추출

사용자가 요약이나 일정, 할 일을 물어보면 적절한 도구를 사용해서 정보를 조회하고 친절하게 정리해서 알려줘.""",
    )

    yield

    # 종료 시 연결 해제
    if mcp_client:
        try:
            await mcp_client.disconnect()
        except:
            pass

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