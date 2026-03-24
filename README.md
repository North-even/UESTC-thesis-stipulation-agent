# UESTC Thesis Assistant (RAG+Agent)

一个基于LangChain和阿里云百炼(Qwen Max)的智能助手，用于回答关于电子科技大学毕业设计/论文的相关问题。

## 项目概述

本项目结合了RAG (Retrieval-Augmented Generation)和Agent技术，通过以下步骤工作：

1. **数据处理**：处理PDF文档并创建FAISS向量数据库
2. **智能检索**：根据用户问题从向量数据库中检索相关信息
3. **Agent推理**：使用Qwen Max模型基于检索到的信息生成准确的回答

## 功能特性

- 📚 基于官方文档回答问题
- 🔍 智能文档检索
- 🤖 基于Qwen Max的Agent推理
- 🎨 友好的Streamlit界面
- 🔄 自动文档处理功能
- 📝 聊天历史记录

## 安装步骤

### 1. 环境准备

确保您的系统已安装Python 3.8+。

### 2. 克隆项目

```bash
git clone <项目地址>
cd agent
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置API密钥

您需要设置阿里云DashScope API密钥：

#### 方法一：环境变量（推荐）

在系统环境变量中设置：

```bash
# Windows
setx DASHSCOPE_API_KEY "您的API密钥"

# Linux/Mac
export DASHSCOPE_API_KEY="您的API密钥"
```

#### 方法二：在应用中输入

运行应用时，在侧边栏输入API密钥。

## 使用方法

### 1. 处理文档

首次运行时，需要处理PDF文档以创建向量数据库：

#### 方法一：命令行处理

```bash
python data_processor.py
```

#### 方法二：应用内处理

运行应用后，在侧边栏点击"Process Documents"按钮。

### 2. 启动应用

```bash
streamlit run app.py
```

### 3. 交互使用

- 在聊天框中输入关于电子科技大学毕业设计/论文的问题
- 系统会检索相关文档并生成准确的回答
- 聊天历史会被保存，便于后续参考

## 项目结构

```
agent/
├── data/                     # PDF文档目录
│   ├── 2025年电子科技大学本科毕业设计（论文）工作手册.pdf
│   └── 电子科技大学毕业设计(论文)管理办法.pdf
├── agent_core.py             # Agent核心逻辑
├── app.py                    # Streamlit应用
├── data_processor.py         # 文档处理脚本
├── requirements.txt          # 依赖项
└── README.md                 # 项目说明
```

## 技术栈

- **LangChain**：用于构建RAG和Agent系统
- **DashScope**：提供Qwen Max模型和embedding服务
- **FAISS**：向量数据库，用于高效检索
- **Streamlit**：交互式Web界面
- **pdfplumber**：PDF文档解析

## 常见问题

### Q: 运行时出现"FAISS index not found"错误

A: 请先运行`python data_processor.py`处理文档，或在应用侧边栏点击"Process Documents"按钮。

### Q: API密钥无效

A: 请确保您的DashScope API密钥有效且具有足够的权限。

### Q: 文档处理失败

A: 检查PDF文件是否损坏，或确保您的API密钥有足够的配额。

## 注意事项

- 本项目需要网络连接以访问DashScope API
- 文档处理可能需要一些时间，取决于文档大小和网络速度
- 请确保您的API密钥安全，不要在代码中硬编码

## 许可证

MIT License
