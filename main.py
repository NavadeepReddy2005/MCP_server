import asyncio

import os
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

SYSTEM_PROMPT = (
    "You are an assistant with file tools. When asked to create a file, you MUST call "
    "create_file with the filename, then call write_file with the same path and the "
    "full file content. Never paste code in your reply instead of calling the tools. "
    "Use simple relative paths like 'palindrome2.py'. When done, reply with one short "
    "sentence saying which file you created."
)


async def main():
    client = MultiServerMCPClient({
        "demo": {
            "transport": "stdio",
            "command": r"C:\Langgraph\.venv\Scripts\python.exe",
            "args": [r"C:\Langgraph\mcp_server.py"],
        },
        "github": {
            "transport": "streamable_http",
            "url": "https://api.githubcopilot.com/mcp/",
            "headers": {
                "Authorization": f"Bearer {os.environ['GITHUB_PERSONAL_ACCESS_TOKEN']}",
                "X-MCP-Toolsets": "repos,issues",
            },
        },
    })

    tools = await client.get_tools()
    print("Loaded tools:", [t.name for t in tools])

    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0).bind_tools(tools)

    async def call_model(state: MessagesState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        return {"messages": [await llm.ainvoke(messages)]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", call_model)
    builder.add_node("tools", ToolNode(tools))


    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    
    graph = builder.compile()

    result = await graph.ainvoke({
        "messages": [("user", 'list out the available tools')]

    })

    print("\nAgent:", result["messages"][-1].content)


asyncio.run(main())