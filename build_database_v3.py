from pathlib import Path
import chromadb


# 1. 設定路徑
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db_v3"


# 2. 建立 V3 資料庫
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_or_create_collection(
    name="company_knowledge_v3"
)


# 3. 準備資料
documents = []
ids = []
metadatas = []


# 4. 讀取文件並改良切分
for file_path in sorted(DATA_DIR.glob("*.txt")):

    content = file_path.read_text(encoding="utf-8")

    paragraphs = [
        paragraph.strip()
        for paragraph in content.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    buffer = ""

    for paragraph in paragraphs:

        # 短段落先合併，不單獨建立向量
        if len(paragraph) < 40:
            buffer += paragraph + "\n"
            continue

        chunk = buffer + paragraph
        chunks.append(chunk.strip())
        buffer = ""

    if buffer:
        if chunks:
            chunks[-1] += "\n" + buffer.strip()
        else:
            chunks.append(buffer.strip())

    for index, chunk in enumerate(chunks):

        documents.append(chunk)

        ids.append(f"{file_path.stem}_{index}")

        metadatas.append({
            "source": file_path.name,
            "chunk": index
        })


# 5. 儲存向量
collection.upsert(
    documents=documents,
    ids=ids,
    metadatas=metadatas
)


print("V3 企業知識庫建立成功！")
print(f"已儲存 {len(documents)} 個文件區塊")