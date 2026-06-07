# ContextSqueeze

🗜️ 面向 AI Agent 的智能上下文压缩工具 —— 零机器学习依赖，实现 60-90% 的 Token 削减。

[English](README.md) | [简体中文](README_zh.md) | [繁體中文](README_zh_TW.md)

---

## 🎉 项目介绍

ContextSqueeze 是一款轻量级、零依赖的 Python 库与 CLI 工具，专为 AI Agent 和大型语言模型（LLM）设计，能够智能压缩上下文内容。它在保留语义完整性的同时，将 Token 使用量降低 60-90%，且**无需任何机器学习模型**。

**灵感来源** [headroom](https://github.com/chopratejas/headroom)，但重新设计，聚焦以下核心优势：
- 🪶 **零依赖** —— 纯 Python 实现，无需 PyTorch / TensorFlow
- ⚡ **即时启动** —— 无需下载模型，无需预热
- 🔧 **开发者优先** —— 简洁 API，易于扩展
- 📦 **单一包体** —— 一次安装，全部搞定

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🧠 **SmartCrusher** | JSON / 结构化数据智能压缩，支持智能截断 |
| 💻 **CodeCompressor** | 支持 8+ 种编程语言的 AST 感知代码压缩 |
| 📝 **TextCompressor** | 基于句子评分的长文本智能摘要 |
| 🔍 **自动检测** | 自动识别内容类型（JSON / 代码 / 文本） |
| 📊 **Token 追踪** | 内置 Token 估算与节省量统计 |
| 🖥️ **CLI 工具** | 命令行界面，支持多种输出格式 |
| 📈 **基准测试** | 内置性能分析工具 |
| 🧪 **充分测试** | 测试覆盖率 95%+ |

## 🚀 快速开始

### 环境要求

- **Python 3.10+**
- 无其他依赖

### 安装

```bash
pip install contextsqueeze
```

### Python API

```python
from contextsqueeze import compress, CompressorType

# 自动检测并压缩
result = compress('{"data": [1, 2, 3, ...]}')
print(f"节省了 {result.savings_percent:.1f}% 的 Token")

# 显式指定类型
result = compress(source_code, compressor=CompressorType.CODE)
print(result.compressed)

# 获取详细统计
print(result.to_json())
```

### CLI 用法

```bash
# 压缩文本
contextsqueeze --text "非常长的文本..."

# 压缩文件
contextsqueeze --file large_log.txt --type code

# 管道输入
cat data.json | contextsqueeze --type json --ratio 0.5

# 查看统计
contextsqueeze --stats

# 运行基准测试
contextsqueeze --benchmark ./my_files/
```

## 📖 详细使用指南

### 压缩类型

| 类型 | 适用场景 | 典型节省率 |
|------|----------|-----------|
| JSON | API 响应、日志、配置 | 50-80% |
| 代码 | 源文件、堆栈跟踪 | 30-60% |
| 文本 | 文档、文章、报告 | 40-70% |

### 压缩比例

通过 `--ratio` 参数控制压缩强度（0.0-1.0）：
- `0.3` —— 温和压缩，保留大部分内容
- `0.6` —— 平衡模式（默认）
- `0.9` —— 强力压缩，仅保留核心内容

### 输出格式

| 格式 | 说明 |
|------|------|
| `summary` | 人类可读，带统计信息（默认） |
| `text` | 仅输出压缩后的文本 |
| `json` | 完整 JSON 结果，含元数据 |

## 💡 设计思路

### 为什么选择 ContextSqueeze？

AI Agent 需要处理海量的上下文内容 —— 工具输出、日志、RAG 片段、对话历史。每一个 Token 都在消耗成本，并挤占有限的上下文窗口。

**ContextSqueeze 的解决之道：**
1. **智能检测** —— 自动识别内容类型
2. **语义保留** —— 去除冗余，保留含义
3. **零开销** —— 无 ML 模型，即时压缩
4. **可逆标记** —— 清晰标注压缩位置

### 技术架构

```
输入文本
    │
    ▼
┌─────────────────┐
│   类型检测      │  → JSON？代码？文本？
└─────────────────┘
    │
    ▼
┌─────────────────┐
│     压缩器      │  → SmartCrusher / CodeCompressor / TextCompressor
└─────────────────┘
    │
    ▼
┌─────────────────┐
│   Token 检查    │  → 确保不会膨胀
└─────────────────┘
    │
    ▼
压缩结果 + 统计信息
```

## 📦 打包与部署

### 从源码安装

```bash
git clone https://github.com/gitstq/ContextSqueeze.git
cd ContextSqueeze
pip install -e .
```

### 开发环境

```bash
pip install -e ".[dev]"
make test
make lint
make check
```

### 构建发布

```bash
make build
```

## 🤝 贡献指南

欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 提交规范

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

## 📄 开源协议

MIT 许可证 —— 详见 [LICENSE](LICENSE)。
