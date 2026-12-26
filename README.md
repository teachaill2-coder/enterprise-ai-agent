# 可自我改進的企業內部知識管理 AI Agent
Self-Improving Enterprise Knowledge AI Agent

## 一、專案簡介

本專案建立一套企業內部知識管理 AI Agent，
協助員工查詢公司規範，並透過工具呼叫完成多步任務。

系統整合：

- Google Gemini 2.5 Flash
- ChromaDB 向量資料庫
- RAG（Retrieval-Augmented Generation）
- 自建 Agent Loop
- MCP（Model Context Protocol）
- 人工確認安全機制
- Docker Compose
- GitHub Actions CI

系統能根據企業文件回答問題，
並標示引用來源，降低自行編造公司規定的風險。

本專案亦透過不同文件切分策略進行評估與改進實驗。

---

## 二、企業應用情境

本系統模擬企業內部員工知識查詢情境。

目前包含三份示範文件：

| 文件 | 內容 |
|---|---|
| leave_policy.txt | 員工請假管理辦法 |
| travel_expense_policy.txt | 出差費用管理辦法 |
| it_security_policy.txt | 資訊安全與帳號管理規範 |

使用者可以詢問：

1. 公司是否要求使用多因素驗證？
2. 員工請假需要提前多久申請？
3. 公司出差住宿費最高補助多少？
4. 公司目前有哪些內部文件？

---

## 三、系統架構

```mermaid
flowchart TD
    A[使用者提出問題] --> B[Gemini Agent]
    B --> C{選擇工具}

    C --> D[企業知識搜尋工具]
    C --> E[MCP 文件清單工具]
    C --> F[模擬修改請求工具]

    D --> G[ChromaDB]
    G --> H[企業內部文件]

    E --> I[MCP Server]
    I --> H

    F --> J[人工確認]
    J --> K[模擬核准或取消]

    D --> L[工具結果]
    E --> L
    F --> L

    L --> B
    B --> M[最終回答與來源]
```

### 系統主要流程

1. 使用者提出問題。
2. Gemini Agent 判斷需要使用的工具。
3. 系統執行工具並取得結果。
4. Agent 根據工具結果判斷是否繼續。
5. 完成任務後產生最終回答。

Agent 設有最多三步的執行限制。

---

## 四、主要功能

### 4.1 Agent 與工具

系統提供三個工具：

| 工具 | 功能 |
|---|---|
| search_company_knowledge | 搜尋企業知識庫 |
| list_company_documents | 透過 MCP 列出企業文件 |
| request_policy_update | 模擬文件修改請求，需人工確認 |

主要程式：

- agent_loop.py
- agent_tools.py
- mcp_server.py
- safe_tools.py

### 4.2 RAG 文件檢索

系統使用 ChromaDB 儲存企業文件向量。

當使用者提出問題時，系統會檢索相關文件，
再由 Gemini 根據檢索內容回答。

回答會標示實際引用的文件來源。

### 4.3 自我改進實驗

本專案比較三種文件處理方式：

| 版本 | 文件區塊數 | 檢索數量 | 關鍵字通過率 |
|---|---:|---:|---:|
| V1 完整文件 | 3 | 2 | 90% |
| V2 段落切分 | 17 | 2 | 40% |
| V2 段落切分 | 17 | 5 | 50% |
| V3 短段落合併 | 13 | 5 | 70% |

每次評估使用相同的 10 題評估集。

V3 相較 V2（檢索 5 個區塊）的關鍵字通過率
由 50% 提升至 70%。

但 V1 仍是本次評估中表現最好的版本。

詳細結果：

[docs/EVAL.md](docs/EVAL.md)

---

## 五、啟動方式

### 5.1 環境需求

- Docker Desktop
- Docker Compose
- Gemini API Key

### 5.2 設定環境變數

在專案根目錄建立 `.env`：

```env
GEMINI_API_KEY=your_api_key_here
```

請將 `your_api_key_here` 替換成自己的 API Key。

請勿將 `.env` 上傳至 GitHub。

### 5.3 Docker Compose 啟動

在專案根目錄執行：

```bash
docker compose up
```

系統會建立企業知識庫並啟動 AI Agent。

### 5.4 容器內互動問答

若需要在終端機中與 Agent 互動，
可另外開啟終端機執行：

```bash
docker compose exec ai-agent python agent_loop.py
```

輸入公司相關問題即可開始查詢。

輸入：

```text
exit
```

可結束互動程式。

---

## 六、自動測試與 CI

本專案使用 GitHub Actions 進行持續整合。

工作流程：

`.github/workflows/ci.yml`

CI 主要執行：

1. 安裝 Python 3.12。
2. 安裝專案相依套件。
3. 檢查 Python 語法。
4. 執行單元測試。

本機測試指令：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 已完成成功執行測試。

---

## 七、安全治理

本系統採用以下安全原則：

1. 企業知識搜尋工具僅提供唯讀查詢。
2. 文件清單工具僅列出文件名稱。
3. 修改請求必須經過人工確認。
4. 修改請求僅為模擬，不會實際修改文件。
5. API Key 透過環境變數提供。
6. Agent 設有最大執行步數限制。

---

## 八、期末專案評分對照

| 評分項目 | 分數 | 對應檔案或證據 |
|---|---:|---|
| S1 Agent 與工具 | 12 | agent_loop.py、agent_tools.py、mcp_server.py、safe_tools.py |
| S2 RAG 與評估 | 8 | rag_main.py、evaluate.py、eval_questions.json |
| S3 一次自我改進 | 8 | build_database_v2.py、build_database_v3.py、docs/EVAL.md |
| S4 容器化與 CI | 8 | Dockerfile、compose.yaml、.github/workflows/ci.yml |
| S5 文件 | 4 | README.md、docs/ |
| S6 發表 | 10 | Demo 與發表證據，待補 |

### S1 測試證據

- [Agent Loop](docs/evidence/s1_agent_loop.png)
- [拒絕高風險操作](docs/evidence/s1_safety_no.png)
- [模擬核准操作](docs/evidence/s1_safety_yes.png)

### S4 測試證據

- [Docker Agent 測試](docs/evidence/s4_docker_agent.png)
- [GitHub Actions 成功紀錄](docs/evidence/s4_github_actions.png)

---

## 九、專案限制

1. 目前使用三份示範企業文件。
2. 自動評估採關鍵字比對，不等同完整語意正確率。
3. 自我改進目前以人工調整檢索策略為主。
4. 文件修改功能僅為模擬。
5. 系統尚未部署至正式企業環境。

---

## 十、專案狀態

目前已完成：

- Agent Loop
- RAG 文件檢索
- MCP 工具呼叫
- 人工確認安全機制
- Docker 容器化
- GitHub Actions 自動測試

後續將完善治理文件、評分證據與期末 Demo。# 可自我改進的企業內部知識管理 AI Agent
Self-Improving Enterprise Knowledge AI Agent

## 一、專案簡介

本專案建立一套企業內部知識管理 AI Agent，
協助員工查詢公司規範，並透過工具呼叫完成多步任務。

系統整合：

- Google Gemini 2.5 Flash
- ChromaDB 向量資料庫
- RAG（Retrieval-Augmented Generation）
- 自建 Agent Loop
- MCP（Model Context Protocol）
- 人工確認安全機制
- Docker Compose
- GitHub Actions CI

系統能根據企業文件回答問題，
並標示引用來源，降低自行編造公司規定的風險。

本專案亦透過不同文件切分策略進行評估與改進實驗。

---

## 二、企業應用情境

本系統模擬企業內部員工知識查詢情境。

目前包含三份示範文件：

| 文件 | 內容 |
|---|---|
| leave_policy.txt | 員工請假管理辦法 |
| travel_expense_policy.txt | 出差費用管理辦法 |
| it_security_policy.txt | 資訊安全與帳號管理規範 |

使用者可以詢問：

1. 公司是否要求使用多因素驗證？
2. 員工請假需要提前多久申請？
3. 公司出差住宿費最高補助多少？
4. 公司目前有哪些內部文件？

---

## 三、系統架構

```mermaid
flowchart TD
    A[使用者提出問題] --> B[Gemini Agent]
    B --> C{選擇工具}

    C --> D[企業知識搜尋工具]
    C --> E[MCP 文件清單工具]
    C --> F[模擬修改請求工具]

    D --> G[ChromaDB]
    G --> H[企業內部文件]

    E --> I[MCP Server]
    I --> H

    F --> J[人工確認]
    J --> K[模擬核准或取消]

    D --> L[工具結果]
    E --> L
    F --> L

    L --> B
    B --> M[最終回答與來源]
```

### 系統主要流程

1. 使用者提出問題。
2. Gemini Agent 判斷需要使用的工具。
3. 系統執行工具並取得結果。
4. Agent 根據工具結果判斷是否繼續。
5. 完成任務後產生最終回答。

Agent 設有最多三步的執行限制。

---

## 四、主要功能

### 4.1 Agent 與工具

系統提供三個工具：

| 工具 | 功能 |
|---|---|
| search_company_knowledge | 搜尋企業知識庫 |
| list_company_documents | 透過 MCP 列出企業文件 |
| request_policy_update | 模擬文件修改請求，需人工確認 |

主要程式：

- agent_loop.py
- agent_tools.py
- mcp_server.py
- safe_tools.py

### 4.2 RAG 文件檢索

系統使用 ChromaDB 儲存企業文件向量。

當使用者提出問題時，系統會檢索相關文件，
再由 Gemini 根據檢索內容回答。

回答會標示實際引用的文件來源。

### 4.3 自我改進實驗

本專案比較三種文件處理方式：

| 版本 | 文件區塊數 | 檢索數量 | 關鍵字通過率 |
|---|---:|---:|---:|
| V1 完整文件 | 3 | 2 | 90% |
| V2 段落切分 | 17 | 2 | 40% |
| V2 段落切分 | 17 | 5 | 50% |
| V3 短段落合併 | 13 | 5 | 70% |

每次評估使用相同的 10 題評估集。

V3 相較 V2（檢索 5 個區塊）的關鍵字通過率
由 50% 提升至 70%。

但 V1 仍是本次評估中表現最好的版本。

詳細結果：

[docs/EVAL.md](docs/EVAL.md)

---

## 五、啟動方式

### 5.1 環境需求

- Docker Desktop
- Docker Compose
- Gemini API Key

### 5.2 設定環境變數

在專案根目錄建立 `.env`：

```env
GEMINI_API_KEY=your_api_key_here
```

請將 `your_api_key_here` 替換成自己的 API Key。

請勿將 `.env` 上傳至 GitHub。

### 5.3 Docker Compose 啟動

在專案根目錄執行：

```bash
docker compose up
```

系統會建立企業知識庫並啟動 AI Agent。

### 5.4 容器內互動問答

若需要在終端機中與 Agent 互動，
可另外開啟終端機執行：

```bash
docker compose exec ai-agent python agent_loop.py
```

輸入公司相關問題即可開始查詢。

輸入：

```text
exit
```

可結束互動程式。

---

## 六、自動測試與 CI

本專案使用 GitHub Actions 進行持續整合。

工作流程：

`.github/workflows/ci.yml`

CI 主要執行：

1. 安裝 Python 3.12。
2. 安裝專案相依套件。
3. 檢查 Python 語法。
4. 執行單元測試。

本機測試指令：

```bash
python -m unittest discover -s tests -v
```

GitHub Actions 已完成成功執行測試。

---

## 七、安全治理

本系統採用以下安全原則：

1. 企業知識搜尋工具僅提供唯讀查詢。
2. 文件清單工具僅列出文件名稱。
3. 修改請求必須經過人工確認。
4. 修改請求僅為模擬，不會實際修改文件。
5. API Key 透過環境變數提供。
6. Agent 設有最大執行步數限制。

---

## 八、期末專案評分對照

| 評分項目 | 分數 | 對應檔案或證據 |
|---|---:|---|
| S1 Agent 與工具 | 12 | agent_loop.py、agent_tools.py、mcp_server.py、safe_tools.py |
| S2 RAG 與評估 | 8 | rag_main.py、evaluate.py、eval_questions.json |
| S3 一次自我改進 | 8 | build_database_v2.py、build_database_v3.py、docs/EVAL.md |
| S4 容器化與 CI | 8 | Dockerfile、compose.yaml、.github/workflows/ci.yml |
| S5 文件 | 4 | README.md、docs/ |
| S6 發表 | 10 | Demo 與發表證據，待補 |

### S1 測試證據

- [Agent Loop](docs/evidence/s1_agent_loop.png)
- [拒絕高風險操作](docs/evidence/s1_safety_no.png)
- [模擬核准操作](docs/evidence/s1_safety_yes.png)

### S2 RAG 評估證據

- [RAG 10 題評估結果](docs/evidence/s2_rag_evaluation.png)

### S3 自我改進證據

- [V2 評估結果](docs/evidence/s3_v2_evaluation.png)
- [V3 評估結果](docs/evidence/s3_v3_evaluation.png)
- [完整評估與自我改進紀錄](docs/EVAL.md)

### S4 測試證據

- [Docker Agent 測試](docs/evidence/s4_docker_agent.png)
- [GitHub Actions 成功紀錄](docs/evidence/s4_github_actions.png)

---

## 九、專案限制

1. 目前使用三份示範企業文件。
2. 自動評估採關鍵字比對，不等同完整語意正確率。
3. 自我改進目前以人工調整檢索策略為主。
4. 文件修改功能僅為模擬。
5. 系統尚未部署至正式企業環境。

---

## 十、專案狀態

目前已完成：

- Agent Loop
- RAG 文件檢索
- MCP 工具呼叫
- 人工確認安全機制
- Docker 容器化
- GitHub Actions 自動測試

後續將完善治理文件、評分證據與期末 Demo。