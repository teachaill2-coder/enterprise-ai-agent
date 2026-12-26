from pathlib import Path
import chromadb


# 1. 設定資料庫位置
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db_v2"


# 2. 連接 V2 資料庫
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_collection(
    name="company_knowledge_v2"
)


# 3. 輸入問題
question = input("請輸入公司相關問題：").strip()


# 4. 搜尋最相關的 5 個區塊
results = collection.query(
    query_texts=[question],
    n_results=5,
    include=["documents", "metadatas", "distances"]
)


# 5. 顯示搜尋結果
print("\n搜尋結果：")

for i, document in enumerate(results["documents"][0]):

    source = results["metadatas"][0][i]["source"]
    distance = results["distances"][0][i]

    print(f"\n第 {i + 1} 筆")
    print(f"資料來源：{source}")
    print(f"距離分數：{distance:.4f}")
    print(f"文件內容：\n{document}")