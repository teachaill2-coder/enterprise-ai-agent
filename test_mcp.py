import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


# 1. 設定 MCP Server 路徑
BASE_DIR = Path(__file__).resolve().parent

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(BASE_DIR / "mcp_server.py")]
)


# 2. 測試 MCP 連線
async def main():

    print("正在連接 MCP Server...")

    async with Client(server_params) as client:

        # 3. 查看 Server 提供哪些工具
        tools = await client.list_tools()

        print("\nMCP 工具清單：")

        for tool in tools.tools:
            print("-", tool.name)

        # 4. 透過 MCP 呼叫工具
        result = await client.call_tool(
            "list_company_documents",
            {}
        )

        print("\nMCP 工具執行結果：")

        if result.is_error:
            print("工具執行失敗：", result)
        else:
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


# 5. 執行程式
if __name__ == "__main__":
    asyncio.run(main())