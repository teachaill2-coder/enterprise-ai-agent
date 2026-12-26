from pathlib import Path
from mcp.server import MCPServer


# 1. 建立 MCP Server
mcp = MCPServer("Enterprise Knowledge MCP Server")


# 2. 設定公司文件資料夾
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


# 3. 建立 MCP 工具
@mcp.tool()
def list_company_documents() -> list[str]:
    """
    列出企業內部知識庫目前有哪些文件。
    """

    files = sorted(DATA_DIR.glob("*.txt"))

    return [file.name for file in files]


# 4. 啟動 MCP Server
if __name__ == "__main__":
    mcp.run()