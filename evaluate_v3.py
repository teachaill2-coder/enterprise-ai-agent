import os
import json
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from google import genai


# 1. 設定路徑與 API
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("找不到 GEMINI_API_KEY")

gemini_client = genai.Client(api_key=api_key)


# 2. 連接 ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma_db_v3")
)

collection = chroma_client.get_collection(
    name="company_knowledge_v3"
)


# 3. 讀取評估題目
with open(BASE_DIR / "eval_questions.json", "r", encoding="utf-8") as file:
    questions = json.load(file)


# 4. 正規化文字，避免數字逗號造成誤判
def normalize_text(text):
    text = text.lower()
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    return text


# 5. RAG 回答函式
def ask_rag(question):

    results = collection.query(
        query_texts=[question],
        n_results=5
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = ""

    for document, metadata in zip(documents, metadatas):
        context += (
            f"\n資料來源：{metadata['source']}\n"
            f"文件內容：{document}\n"
        )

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
{context}

使用者問題：
{question}
"""

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    answer = response.text or ""

    return answer


# 6. 執行評估
correct_count = 0

print("開始執行 RAG 評估...\n")

for item in questions:

    question = item["question"]
    expected_keywords = item["expected_keywords"]

    print(f"第 {item['id']} 題：{question}")

    try:
        answer = ask_rag(question)

        normalized_answer = normalize_text(answer)

        is_correct = all(
            normalize_text(keyword) in normalized_answer
            for keyword in expected_keywords
        )

        if is_correct:
            correct_count += 1

        print("AI 回答：", answer)
        print("評估結果：", "正確" if is_correct else "錯誤")

    except Exception as e:
        print("發生錯誤：", e)
        print("評估結果：錯誤")

    print("-" * 40)


# 7. 計算正確率
total = len(questions)

accuracy = (correct_count / total * 100) if total else 0

print("\n========== 評估結果 ==========")
print(f"總題數：{total}")
print(f"答對題數：{correct_count}")
print(f"正確率：{accuracy:.1f}%")
