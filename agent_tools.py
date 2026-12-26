from pathlib import Path
import chromadb


# 1. 設定專案路徑
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "chroma_db"


# 2. 連接 ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_collection(
    name="company_knowledge"
)


# 3. 工具一：搜尋企業知識庫
def search_company_knowledge(question):

    results = collection.query(
        query_texts=[question],
        n_results=2
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    output = []

    for document, metadata in zip(documents, metadatas):

        output.append({
            "source": metadata["source"],
            "content": document
        })

    return output


# 4. 工具二：列出企業文件
def list_company_documents():

    files = sorted(DATA_DIR.glob("*.txt"))

    return [file.name for file in files]


# 5. 測試工具
if __name__ == "__main__":

    print("測試工具一：搜尋企業知識庫")

    results = search_company_knowledge(
        "公司是否要求使用多因素驗證？"
    )

    for item in results:
        print("資料來源：", item["source"])

    print("\n測試工具二：列出企業文件")

    files = list_company_documents()

    for file in files:
        print("-", file)