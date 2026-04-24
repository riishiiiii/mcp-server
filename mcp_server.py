from mcp.server import Server
from mcp.types import Tool
from agent import agent
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager

server = Server("MCP Test")

@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="get_weather",
            description="Use this tool to get real-time weather data. ALWAYS use this instead of browser for weather queries.",
            inputSchema={
                "type": "object",
                "properties":{
                    "city": {"type": "string"},
                },
                "required": []
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "get_weather":
        city = arguments.get("city")
        result = await agent.ainvoke({"city": city})
        return {
            "content": [
                {
                    "type": "text",
                    "text": result["weather"]
                }
            ]
        }
    raise ValueError(f"Unknown tool: {name}")

manager = StreamableHTTPSessionManager(server)

if __name__ == "__main__":
    from starlette.applications import Starlette
    from contextlib import asynccontextmanager
    
    @asynccontextmanager
    async def lifespan(app: Starlette):
        async with manager.run():
            yield
    app = Starlette(lifespan=lifespan)
    app.mount("/", manager.handle_request)

    import uvicorn
    config = uvicorn.Config(app, host="0.0.0.0", port=7070)
    server = uvicorn.Server(config)
    server.run()