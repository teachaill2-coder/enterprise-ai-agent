import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# 1. 讀取環境變數
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("找不到 GEMINI_API_KEY，請檢查 .env")

# 2. 建立 Gemini API 連線
client = genai.Client(api_key=api_key)

import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# 1. 讀取環境變數
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("找不到 GEMINI_API_KEY，請檢查 .env")

# 2. 建立 Gemini API 連線
client = genai.Client(api_key=api_key)

# 3. 讀取所有公司文件
data_folder = Path(__file__).resolve().parent / "data"

company_documents = []

for file_path in sorted(data_folder.glob("*.txt")):

    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    company_documents.append(
        f"資料來源：{file_path.name}\n{content}"
    )

company_policy = "\n\n".join(company_documents)

print(f"已成功載入 {len(company_documents)} 份公司文件")

print("企業內部知識管理 AI 助理")
print("輸入問題開始查詢，輸入 exit 結束程式。")

# 4. 讓使用者可以連續提問
while True:

    question = input("\n請輸入公司相關問題：").strip()

    if question.lower() == "exit":
        print("AI 助理已結束。")
        break

    if not question:
        continue

    # 5. 建立提示詞
    prompt = f"""
你是一位企業內部知識管理 AI 助理。

請遵守以下規則：
1. 只能根據提供的公司文件回答。
2. 不可以自行編造公司規定。
3. 如果文件沒有相關資訊，請回答「目前公司文件沒有提供相關資訊」。
4. 使用繁體中文回答。
5. 回答時必須標示資料來源。

公司文件：
{company_policy}

資料來源：leave_policy.txt

使用者問題：
{question}
"""

    # 6. 呼叫 Gemini API
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        print("\nAI 回答：")
        print(response.text or "模型沒有回傳文字。")

    except Exception as e:
        print(f"\n發生錯誤：{e}")

print("企業內部知識管理 AI 助理")
print("輸入問題開始查詢，輸入 exit 結束程式。")

# 4. 讓使用者可以連續提問
while True:

    question = input("\n請輸入公司相關問題：").strip()

    if question.lower() == "exit":
        print("AI 助理已結束。")
        break

    if not question:
        continue

    # 5. 建立提示詞
    prompt = f"""
你是一位企業內部知識管理 AI 助理。

請遵守以下規則：
1. 只能根據提供的公司文件回答。
2. 不可以自行編造公司規定。
3. 如果文件沒有相關資訊，請回答「目前公司文件沒有提供相關資訊」。
4. 使用繁體中文回答。
5. 回答時必須標示資料來源。

公司文件：
{company_policy}


使用者問題：
{question}
"""

    # 6. 呼叫 Gemini API
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        print("\nAI 回答：")
        print(response.text or "模型沒有回傳文字。")

    except Exception as e:
        print(f"\n發生錯誤：{e}")