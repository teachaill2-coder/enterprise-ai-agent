from pathlib import Path
import chromadb


# 1. 設定路徑
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db_v2"


# 2. 建立新版資料庫
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_or_create_collection(
    name="company_knowledge_v2"
)


# 3. 準備文件資料
documents = []
ids = []
metadatas = []


# 4. 讀取並切分文件
for file_path in sorted(DATA_DIR.glob("*.txt")):

    content = file_path.read_text(encoding="utf-8")

    # 依照空白行切分段落
    chunks = [
        chunk.strip()
        for chunk in content.split("\n\n")
        if chunk.strip()
    ]

    for index, chunk in enumerate(chunks):

        documents.append(chunk)

        ids.append(
            f"{file_path.stem}_{index}"
        )

        metadatas.append({
            "source": file_path.name,
            "chunk": index
        })


# 5. 儲存到 ChromaDB
collection.upsert(
    documents=documents,
    ids=ids,
    metadatas=metadatas
)


print("新版企業知識庫建立成功！")
print(f"已儲存 {len(documents)} 個文件區塊")