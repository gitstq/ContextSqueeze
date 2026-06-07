# ContextSqueeze

🗜️ 面向 AI Agent 的智慧型上下文壓縮工具 —— 零機器學習依賴，實現 60-90% 的 Token 削減。

[English](README.md) | [简体中文](README_zh.md) | [繁體中文](README_zh_TW.md)

---

## 🎉 專案介紹

ContextSqueeze 是一款輕量級、零依賴的 Python 函式庫與 CLI 工具，專為 AI Agent 與大型語言模型（LLM）設計，能夠智慧壓縮上下文內容。它在保留語意完整性的同時，將 Token 使用量降低 60-90%，且**無需任何機器學習模型**。

**靈感來源** [headroom](https://github.com/chopratejas/headroom)，但重新設計，聚焦以下核心優勢：
- 🪶 **零依賴** —— 純 Python 實作，無需 PyTorch / TensorFlow
- ⚡ **即時啟動** —— 無需下載模型，無需預熱
- 🔧 **開發者優先** —— 簡潔 API，易於擴展
- 📦 **單一套件** —— 一次安裝，全部搞定

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🧠 **SmartCrusher** | JSON / 結構化資料智慧壓縮，支援智慧截斷 |
| 💻 **CodeCompressor** | 支援 8+ 種程式語言的 AST 感知程式碼壓縮 |
| 📝 **TextCompressor** | 基於句子評分的長文本智慧摘要 |
| 🔍 **自動偵測** | 自動識別內容類型（JSON / 程式碼 / 文字） |
| 📊 **Token 追蹤** | 內建 Token 估算與節省量統計 |
| 🖥️ **CLI 工具** | 命令列介面，支援多種輸出格式 |
| 📈 **基準測試** | 內建效能分析工具 |
| 🧪 **充分測試** | 測試覆蓋率 95%+ |

## 🚀 快速開始

### 環境需求

- **Python 3.10+**
- 無其他依賴

### 安裝

```bash
pip install contextsqueeze
```

### Python API

```python
from contextsqueeze import compress, CompressorType

# 自動偵測並壓縮
result = compress('{"data": [1, 2, 3, ...]}')
print(f"節省了 {result.savings_percent:.1f}% 的 Token")

# 明確指定類型
result = compress(source_code, compressor=CompressorType.CODE)
print(result.compressed)

# 取得詳細統計
print(result.to_json())
```

### CLI 用法

```bash
# 壓縮文字
contextsqueeze --text "非常長的文字..."

# 壓縮檔案
contextsqueeze --file large_log.txt --type code

# 管線輸入
cat data.json | contextsqueeze --type json --ratio 0.5

# 查看統計
contextsqueeze --stats

# 執行基準測試
contextsqueeze --benchmark ./my_files/
```

## 📖 詳細使用指南

### 壓縮類型

| 類型 | 適用場景 | 典型節省率 |
|------|----------|-----------|
| JSON | API 回應、日誌、設定 | 50-80% |
| 程式碼 | 原始碼檔案、堆疊追蹤 | 30-60% |
| 文字 | 文件、文章、報告 | 40-70% |

### 壓縮比例

透過 `--ratio` 參數控制壓縮強度（0.0-1.0）：
- `0.3` —— 溫和壓縮，保留大部分內容
- `0.6` —— 平衡模式（預設）
- `0.9` —— 強力壓縮，僅保留核心內容

### 輸出格式

| 格式 | 說明 |
|------|------|
| `summary` | 人類可讀，含統計資訊（預設） |
| `text` | 僅輸出壓縮後的文字 |
| `json` | 完整 JSON 結果，含詮釋資料 |

## 💡 設計思路

### 為什麼選擇 ContextSqueeze？

AI Agent 需要處理海量的上下文內容 —— 工具輸出、日誌、RAG 片段、對話歷史。每一個 Token 都在消耗成本，並擠占有限的上下文視窗。

**ContextSqueeze 的解決之道：**
1. **智慧偵測** —— 自動識別內容類型
2. **語意保留** —— 去除冗餘，保留含義
3. **零開銷** —— 無 ML 模型，即時壓縮
4. **可逆標記** —— 清晰標註壓縮位置

### 技術架構

```
輸入文字
    │
    ▼
┌─────────────────┐
│   類型偵測      │  → JSON？程式碼？文字？
└─────────────────┘
    │
    ▼
┌─────────────────┐
│     壓縮器      │  → SmartCrusher / CodeCompressor / TextCompressor
└─────────────────┘
    │
    ▼
┌─────────────────┐
│   Token 檢查    │  → 確保不會膨脹
└─────────────────┘
    │
    ▼
壓縮結果 + 統計資訊
```

## 📦 打包與部署

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/ContextSqueeze.git
cd ContextSqueeze
pip install -e .
```

### 開發環境

```bash
pip install -e ".[dev]"
make test
make lint
make check
```

### 建置發布

```bash
make build
```

## 🤝 貢獻指南

歡迎貢獻！請參閱 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 提交規範

- `feat:` 新增功能
- `fix:` 修復問題
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

## 📄 開源協議

MIT 授權條款 —— 詳見 [LICENSE](LICENSE)。
