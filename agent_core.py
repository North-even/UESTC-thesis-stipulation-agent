import os
import logging
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import create_retriever_tool
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()


def get_retriever(index_path="faiss_index"):
    """Load FAISS index and return a retriever."""
    try:
        if not os.path.exists(index_path):
            logger.warning(f"FAISS index not found at {index_path}")
            return None

        logger.info("Initializing DashScope Embeddings...")
        embeddings = DashScopeEmbeddings(model="text-embedding-v2")

        logger.info(f"Loading FAISS index from {index_path}...")
        vectorstore = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
        logger.info("FAISS index loaded successfully")
        return retriever
    except Exception as e:
        logger.error(f"Error loading FAISS index: {e}")
        return None


def create_agent():
    """Build and return a simplified LangChain Agent executor."""
    try:
        # Ensure API Key is set
        dashscope_api_key = os.environ.get("DASHSCOPE_API_KEY")
        if not dashscope_api_key or dashscope_api_key == "your_api_key_here":
            raise ValueError("DASHSCOPE_API_KEY not set.")

        logger.info("Initializing Chat LLM via Aliyun Bailian Compatible API...")
        llm = ChatOpenAI(
            api_key=dashscope_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            model="qwen-max",
            temperature=0.1
        )

        # 1. Get Retriever Tool
        retriever = get_retriever()
        if not retriever:
            raise FileNotFoundError("FAISS index not found. Please run data_processor.py first.")

        logger.info("Creating retriever tool...")
        retriever_tool = create_retriever_tool(
            retriever,
            name="uestc_thesis_search",
            description="Search for information about UESTC (电子科技大学) graduation thesis (毕业设计/论文) rules, scheduling, formatting, and management. You must use this tool to answer any questions related to the thesis."
        )
        tools = [retriever_tool]

        # 创建一个简单的代理类，绕过复杂的AgentExecutor导入问题
        class SimpleAgentExecutor:
            def __init__(self, llm, retriever_tool):
                self.llm = llm
                self.retriever_tool = retriever_tool
            
            def invoke(self, agent_input):
                # 获取用户输入
                input_text = agent_input["input"]
                chat_history = agent_input.get("chat_history", [])
                
                # 使用检索工具获取相关信息
                try:
                    retrieved_info = self.retriever_tool.run(input_text)
                    
                    # 构造最终的回复
                    response_prompt = f"""你是电子科技大学毕业设计/论文方面的专家助手。
基于以下检索到的信息，用中文回答用户问题：
检索信息: {retrieved_info}

用户问题: {input_text}

请基于提供的信息准确回答，如果信息不足，请说明无法确定。"""
                    
                    # 生成回复
                    response = self.llm.invoke(response_prompt)
                    
                    return {"output": response.content}
                except Exception as e:
                    logger.error(f"Error in agent execution: {e}")
                    return {"output": "抱歉，处理您的请求时出现了错误。"}
        
        # 返回简化版代理执行器
        agent_executor = SimpleAgentExecutor(llm, retriever_tool)
        logger.info("Simple agent created successfully")
        return agent_executor
        
    except Exception as e:
        logger.error(f"Error creating agent: {e}")
        raise