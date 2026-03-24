# AGENTS.md - UESTC Thesis Assistant 项目规范

## 一、构建/格式化/测试命令

### 1.1 构建与运行
- **启动应用**:  
  ```bash
  streamlit run app.py
  ```
  依赖环境变量 `DASHSCOPE_API_KEY`，该变量可通过 `.env` 文件或直接在代码中设置（不推荐）。

- **处理文档**:  
  ```bash
  python data_processor.py
  ```
  该脚本会：
  1. 从 `data/` 目录加载 PDF 文件
  2. 使用 `PDFPlumberLoader` 解析内容
  3. 通过 `RecursiveCharacterTextSplitter` 分块
  4. 用 `DashScopeEmbeddings` 生成向量
  5. 存储为 `faiss_index/` 目录下的 FAISS 索引

### 1.2 测试（当前未实现）
- **现状**: 项目无单元测试或集成测试套件  
- **建议**: 可通过以下方式补充测试：
  ```bash
  # 安装测试工具（需手动添加到 requirements.txt）
  pip install pytest pytest-cov

  # 示例测试命令（需自行编写测试用例）
  pytest tests/ --cov=agent_core --cov-report=html
  ```

### 1.3 代码格式化
- **现状**: 无强制格式化工具配置  
- **建议**: 可使用 `ruff` 或 `black`：
  ```bash
  # 安装格式化工具
  pip install ruff

  # 格式化代码
  ruff format .
  ```

---

## 二、代码风格指南

### 2.1 导入规范
- 按字母顺序导入模块，避免通配符导入：
  ```python
  import os
  import logging
  from langchain_community.vectorstores import FAISS
  ```

### 2.2 命名约定
- **变量/函数**: `snake_case`（如 `process_documents`, `get_retriever`）
- **类**: `PascalCase`（如未发现具体类名）
- **常量**: `UPPER_SNAKE_CASE`（如 `DASHSCOPE_API_KEY`）

### 2.3 错误处理
- 使用 `try-except` 捕获具体异常，避免裸露 `except:`：
  ```python
  try:
      vectorstore = FAISS.load_local(...)
  except FileNotFoundError as e:
      logger.error(f"索引文件缺失: {e}")
  ```

### 2.4 类型提示
- 使用 `type hints` 注释参数和返回值：
  ```python
  def get_retriever(index_path: str = "faiss_index") -> FAISS | None:
      ...
  ```

### 2.5 日志记录
- 使用 `logging` 模块替代 `print`，按严重程度分级：
  ```python
  logging.info("初始化嵌入模型...")
  logging.warning("FAISS 索引未找到")
  logging.error(f"加载索引失败: {e}")
  ```

### 2.6 文档字符串
- 遵循 Google 风格，描述功能、参数和返回值：
  ```python
  def process_documents(data_dir: str = "data", index_path: str = "faiss_index") -> None:
      """处理文档并创建 FAISS 索引。

      Args:
          data_dir: 包含 PDF 文件的目录路径
          index_path: 保存 FAISS 索引的路径
      """
  ```

---

## 三、工具与依赖

### 3.1 依赖管理
- **当前依赖**（`requirements.txt`）:
  ```
  langchain>=0.2.0
  dashscope>=1.14.0
  faiss-cpu>=1.7.4
  pdfplumber>=0.10.3
  streamlit>=1.30.0
  ```

### 3.2 环境变量
- **关键变量**:
  ```env
  DASHSCOPE_API_KEY=your_api_key_here
  ```

---

## 四、未发现的规则文件

- **Cursor 规则**: 未找到 `.cursor/rules/` 或 `.cursorrules` 文件
- **Copilot 指南**: 未找到 `.github/copilot-instructions.md` 文件

---

## 五、补充建议

1. **测试框架**: 建议添加 `pytest` 测试套件，覆盖核心逻辑（如 `agent_core.create_agent()`）
2. **CI/CD**: 可集成 GitHub Actions 实现自动测试和部署
3. **类型检查**: 使用 `mypy` 进行静态类型检查：
   ```bash
   pip install mypy
   mypy agent_core.py app.py
   ```