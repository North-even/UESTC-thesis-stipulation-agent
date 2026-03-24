import streamlit as st
import os
import subprocess
import sys
from agent_core import create_agent
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(page_title="UESTC Thesis Assistant", page_icon="🎓", layout="wide")

# 初始化聊天记录 (提前初始化，防止后续按钮报错)
if "messages" not in st.session_state:
    st.session_state.messages = []

# Ensure API key is set
if "DASHSCOPE_API_KEY" not in os.environ:
    api_key_input = st.sidebar.text_input("Enter your DashScope API Key (qwen-max)", type="password")
    if api_key_input:
        os.environ["DASHSCOPE_API_KEY"] = api_key_input
        st.sidebar.success("API Key saved for this session.")
    else:
        st.sidebar.warning("Please enter your Aliyun DashScope API Key to continue.")
        st.stop()
else:
    st.sidebar.success("API Key found in environment variables.")

# Check if FAISS index exists
faiss_index_exists = os.path.exists("faiss_index")

# Sidebar options
st.sidebar.title("Settings")

# 显式复制当前环境变量给子进程使用
custom_env = os.environ.copy()

# Option to process documents
if not faiss_index_exists:
    st.sidebar.warning("FAISS index not found.")
    if st.sidebar.button("Process Documents"):
        with st.spinner("Processing documents... This may take a while."):
            try:
                # [优化点 2]: 显式传入 env=custom_env 确保子进程拿到 API Key
                result = subprocess.run([sys.executable, "data_processor.py"],
                                        capture_output=True, text=True, env=custom_env)
                if result.returncode == 0:
                    st.sidebar.success("Documents processed successfully!")
                    # [优化点 1]: 使用 st.rerun() 替代废弃的 st.experimental_rerun()
                    st.rerun()
                else:
                    st.sidebar.error(f"Error processing documents: {result.stderr}")
            except Exception as e:
                st.sidebar.error(f"Error running data processor: {e}")
else:
    st.sidebar.success("FAISS index found.")
    if st.sidebar.button("Re-process Documents"):
        with st.spinner("Re-processing documents... This may take a while."):
            try:
                result = subprocess.run([sys.executable, "data_processor.py"],
                                        capture_output=True, text=True, env=custom_env)
                if result.returncode == 0:
                    st.sidebar.success("Documents re-processed successfully!")
                    # Clear session state to reload agent
                    if "agent_executor" in st.session_state:
                        del st.session_state.agent_executor
                    st.rerun()
                else:
                    st.sidebar.error(f"Error re-processing documents: {result.stderr}")
            except Exception as e:
                st.sidebar.error(f"Error running data processor: {e}")

# Clear chat history button
if st.sidebar.button("Clear Chat History"):
    st.session_state.messages = []
    st.sidebar.success("Chat history cleared.")
    st.rerun()  # 清除后刷新一下界面更干净

# Verify FAISS index exists before proceeding
if not faiss_index_exists:
    st.error("FAISS index not found. Please process the documents first using the button in the sidebar.")
    st.stop()

st.title("🎓 UESTC Thesis Assistant (RAG+Agent)")
st.markdown(
    "A LangChain-based Agent that uses Qwen Max to answer questions about the UESTC Graduation Thesis based on official documents.")

# Initialize Agent
if "agent_executor" not in st.session_state:
    try:
        with st.spinner("Initializing Agent..."):
            st.session_state.agent_executor = create_agent()
    except Exception as e:
        st.error(f"Error initializing Agent: {e}")
        st.stop()

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question about the UESTC graduation thesis..."):
    # Display user message
    st.chat_message("user").markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking & Searching Documents..."):
            try:
                # Convert session_state to Langchain message history
                chat_history = []
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        chat_history.append(HumanMessage(content=msg["content"]))
                    elif msg["role"] == "assistant":
                        chat_history.append(AIMessage(content=msg["content"]))

                # Update session state with new user message
                st.session_state.messages.append({"role": "user", "content": prompt})

                # Invoke the agent
                response = st.session_state.agent_executor.invoke({
                    "input": prompt,
                    "chat_history": chat_history
                })
                output = response["output"]
                st.markdown(output)

                # Add assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": output})
            except Exception as e:
                error_message = f"An error occurred: {e}"
                st.error(error_message)
                # Add error message to chat history
                st.session_state.messages.append({"role": "assistant", "content": error_message})