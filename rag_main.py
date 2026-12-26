import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai


# 1. 讀取環境變數
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("找不到 GEMINI_API_KEY，請檢查 .env")


# 2. 連接 Gemini
gemini_client = genai.Client(api_key=api_key)


# 3. 連接 ChromaDB
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db"

chroma_client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = chroma_client.get_collection(
    name="company_knowledge"
)


print("企業內部知識管理 RAG AI 助理")
print("輸入問題開始查詢，輸入 exit 結束程式。")


# 4. 讓使用者連續提問
while True:

    question = input("\n請輸入公司相關問題：").strip()

    if question.lower() == "exit":
        print("AI 助理已結束。")
        break

    if not question:
        continue


    # 5. 從向量資料庫搜尋相關文件
    results = collection.query(
        query_texts=[question],
        n_results=2
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]


    # 6. 整理搜尋結果
    retrieved_context = ""

    for i, document in enumerate(documents):

        source = metadatas[i]["source"]

        retrieved_context += (
            f"\n資料來源：{source}\n"
            f"文件內容：{document}\n"
        )


    # 7. 建立 Prompt
    prompt = f"""
你是一位企業內部知識管理 AI 助理。

請遵守以下規則：
1. 只能根據檢索到的公司文件回答。
2. 不可以自行編造公司規定。
3. 如果文件沒有相關資訊，請回答「目前公司文件沒有提供相關資訊」。
4. 使用繁體中文回答。
5. 回答時必須標示實際使用的資料來源。
6. 不可以引用與回答無關的文件。

檢索到的公司文件：
{retrieved_context}

使用者問題：
{question}
"""


    # 8. 呼叫 Gemini
    try:

        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        print("\nAI 回答：")
        print(response.text or "模型沒有回傳文字。")

        print("\n本次檢索來源：")

        for metadata in metadatas:
            print("-", metadata["source"])

    except Exception as e:
        print(f"\n發生錯誤：{e}")