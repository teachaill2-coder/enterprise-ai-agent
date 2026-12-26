import os
import json
import asyncio
import sys
from safe_tools import request_policy_update

from pathlib import Path
from mcp import Client, StdioServerParameters

from dotenv import load_dotenv
from google import genai

from agent_tools import search_company_knowledge


# 1. 讀取 API Key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("找不到 GEMINI_API_KEY")

client = genai.Client(api_key=api_key)


# 2. Agent 最大執行步數
MAX_STEPS = 3
# MCP Server 路徑
BASE_DIR = Path(__file__).resolve().parent


async def call_mcp_list_documents():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(BASE_DIR / "mcp_server.py")]
    )

    async with Client(server_params) as client:

        result = await client.call_tool(
            "list_company_documents",
            {}
        )

        if result.is_error:
            raise RuntimeError("MCP 工具執行失敗")

        return [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]

# 3. 定義 Agent Prompt
SYSTEM_PROMPT = """
你是一位企業內部知識管理 AI Agent。

你可以使用以下工具：

1. search_company_knowledge
   用途：搜尋企業內部規範。

2. list_company_documents
   用途：列出目前有哪些企業文件。
3. request_policy_update
   用途：當使用者要求修改公司規定時，
   建立模擬修改請求。
   此工具需要使用者人工確認，
   不會實際修改公司文件。

請遵守：
1. 需要公司規定時，必須先使用搜尋工具。
2. 使用者詢問有哪些文件時，使用文件清單工具。
3. 不可以編造公司規定。
4. 回答必須使用繁體中文。
5. 回答公司規定時必須附上來源。
6. 當使用者要求修改公司規定時，
   必須使用 request_policy_update。
7. 未經使用者明確確認，
   不得執行任何修改相關操作。

請先判斷需要哪個工具。

只輸出 JSON，格式如下：

{
  "tool": "工具名稱",
  "reason": "選擇原因"
}
"""


# 4. Agent 執行函式
def run_agent(question):

    tool_history = []
    used_tools = set()

    for step in range(MAX_STEPS):

        print(f"\nAgent 執行步驟：{step + 1}")

        decision_prompt = f"""
{SYSTEM_PROMPT}

使用者問題：
{question}

已執行工具紀錄：
{json.dumps(tool_history, ensure_ascii=False)}

請根據使用者問題與工具結果，決定下一步。

如果需要使用工具，輸出：
{{"tool": "工具名稱", "reason": "原因"}}

如果已經取得足夠資訊，輸出：
{{"tool": "finish", "reason": "已完成"}}

只能輸出 JSON。
"""

        decision = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=decision_prompt
        )

        try:
            decision_data = json.loads(decision.text)
        except Exception:
            print("Agent 無法解析工具選擇結果")
            return

        tool_name = decision_data.get("tool")

        print("Agent 選擇工具：", tool_name)

        if tool_name == "finish":

            answer_prompt = f"""
你是一位企業內部知識管理 AI Agent。

請根據工具執行結果回答使用者。

回答規則：

1. 如果工具是 request_policy_update：
   - 如果結果是「使用者未授權，操作已取消」，
     必須明確回答修改請求已取消。
   - 如果結果包含 approved_simulation，
     必須明確回答已完成模擬核准。
   - 不可以宣稱真的修改公司文件。

2. 如果工具是 search_company_knowledge：
   - 只能根據搜尋到的公司文件回答。
   - 不可以編造公司規定。
   - 必須標示實際引用來源。

3. 如果工具是 list_company_documents：
   - 列出 MCP Server 回傳的企業文件。

4. 如果工具結果沒有相關資訊，
   才回答「目前公司文件沒有提供相關資訊」。

5. 使用繁體中文回答。

工具執行結果：
{json.dumps(tool_history, ensure_ascii=False)}

使用者問題：
{question}
"""

            answer = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=answer_prompt
            )

            print("\nAI 最終回答：")
            print(answer.text or "模型沒有回傳文字。")
            return

        elif tool_name == "search_company_knowledge":

            if tool_name in used_tools:
                print("搜尋工具已使用過，避免重複呼叫。")
                continue

            results = search_company_knowledge(question)

            tool_history.append({
                "tool": tool_name,
                "result": results
            })

            used_tools.add(tool_name)

            print("已完成企業知識庫搜尋。")

        elif tool_name == "list_company_documents":

            if tool_name in used_tools:
                print("文件清單工具已使用過，避免重複呼叫。")
                continue

            print("正在透過 MCP Server 呼叫工具...")

            files = asyncio.run(call_mcp_list_documents())

            tool_history.append({
                "tool": tool_name,
                "result": files
            })

            used_tools.add(tool_name)

            print("已取得企業文件清單。")

        # 新增：需要人工確認的修改請求工具
        elif tool_name == "request_policy_update":

            if tool_name in used_tools:
                print("修改請求工具已使用過。")
                continue

            print("\nAgent 偵測到公司規定修改請求。")

            result = request_policy_update(question)

            tool_history.append({
                "tool": tool_name,
                "result": result
            })

            used_tools.add(tool_name)

            print("安全確認流程已完成。")


        else:
            print("未知工具，請重新選擇。")

    print("\nAgent 已達最大執行步數。")
    print("本次工具執行紀錄：")

    for item in tool_history:
        print("-", item["tool"])

# 5. 主程式
print("企業內部知識管理 AI Agent")
print("輸入 exit 結束程式。")

while True:

    question = input("\n請輸入公司相關問題：").strip()

    if question.lower() == "exit":
        print("Agent 已結束。")
        break

    if not question:
        continue

    run_agent(question)
