from pathlib import Path
import chromadb


# 1. 找到向量資料庫
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db"


# 2. 連接 ChromaDB
client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_collection(
    name="company_knowledge"
)


# 3. 輸入問題
question = input("請輸入公司相關問題：").strip()


# 4. 搜尋最相關的文件
results = collection.query(
    query_texts=[question],
    n_results=2,
    include=["documents", "metadatas", "distances"]
)


# 5. 顯示搜尋結果
print("\n搜尋結果：")

for i, document in enumerate(results["documents"][0]):

    source = results["metadatas"][0][i]["source"]
    distance = results["distances"][0][i]

    print(f"\n資料來源：{source}")
    print(f"距離分數：{distance:.4f}")
    print(f"文件內容：\n{document}")
