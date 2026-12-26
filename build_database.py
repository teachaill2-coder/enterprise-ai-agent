from pathlib import Path
import chromadb


# 1. 設定資料夾位置
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db"


# 2. 建立 ChromaDB 資料庫
client = chromadb.PersistentClient(path=str(DB_DIR))


# 3. 建立企業知識庫
collection = client.get_or_create_collection(
    name="company_knowledge"
)


# 4. 讀取企業文件
documents = []
ids = []
metadatas = []

for file_path in sorted(DATA_DIR.glob("*.txt")):

    content = file_path.read_text(encoding="utf-8")

    documents.append(content)
    ids.append(file_path.stem)
    metadatas.append({"source": file_path.name})


# 5. 儲存文件到向量資料庫
collection.upsert(
    documents=documents,
    ids=ids,
    metadatas=metadatas
)


print("企業知識庫建立成功！")
print(f"已儲存 {len(documents)} 份文件")