import os
from contextlib import asynccontextmanager
from fastapi.params import Query
from fastapi import FastAPI
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.tools import load_mcp_tools
from watchfiles import awatch

# app = FastAPI()
#
# # 전역 변수
# mcp_client = MultiServerMCPClient({
#     "kakao": {
#         "command": "uv",
#         "args": ["--directory", "/Users/johoseong/Projects/kakao-bot-mcp-server", "run", "mcp-kakao"],
#     }
# })
#
# agent = create_agent(
#     model="claude-haiku-4-5-20251001",
#     tools=await client.get_tools(),
#     system_prompt="너는 메신저인 카카오톡의 대화 내용을 요약해주고 맥락에 맞는 답변을 주는 유용한 agent야.",
# )
#
# @app.get("/chat")
# async def chat(query: str = Query(None, min_length=3, max_length=50)):
#     response = await agent.ainvoke({
#         "messages": [HumanMessage(query)]
#     })
#     # 마지막 AI 메시지 추출
#     ai_message = response["messages"][-1].content
#     return {"response": ai_message}

load_dotenv()

# 환경 변수 로드 및 검증
KAKAO_MCP_SERVER_PATH = os.getenv("KAKAO_MCP_SERVER_PATH")
if not KAKAO_MCP_SERVER_PATH:
    raise ValueError("KAKAO_MCP_SERVER_PATH environment variable is required")

# 전역 변수
mcp_client = None
agent = None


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

@app.get("/chat")
async def chat(query: str = Query(..., min_length=3, max_length=200)):
    response = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": query
            }
        ]
    })
    return response


# 동기 버전이 필요하면 (비권장)
@app.get("/sync/chat")
def sync_chat(query: str = Query(..., min_length=3, max_length=200)):
    import asyncio
    response = asyncio.run(agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": query
            }
        ]
    }))
    return response