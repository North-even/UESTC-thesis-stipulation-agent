import os
import argparse
import logging
# [修改点 1]: 改用 PDFPlumberLoader 替代 PyPDFLoader，对中文和表格更友好
from langchain_community.document_loaders import PDFPlumberLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


def get_pdf_files(data_dir="data"):
    """Get list of PDF files from directory."""
    pdf_files = []
    try:
        if os.path.exists(data_dir):
            for f in os.listdir(data_dir):
                if f.endswith(".pdf"):
                    pdf_files.append(os.path.join(data_dir, f))
            logger.info(f"Found {len(pdf_files)} PDF files in {data_dir}")
        else:
            logger.warning(f"Directory {data_dir} does not exist")
    except Exception as e:
        logger.error(f"Error getting PDF files: {e}")
    return pdf_files


def process_documents(data_dir="data", index_path="faiss_index"):
    """Process documents and create FAISS index."""
    try:
        # Ensure API Key is set
        dashscope_api_key = os.environ.get("DASHSCOPE_API_KEY")
        if not dashscope_api_key:
            raise ValueError(
                "DASHSCOPE_API_KEY environment variable is not set. Please set it before running the processor.")

        logger.info(f"Loading PDFs from {data_dir}...")
        pdf_files = get_pdf_files(data_dir)
        if not pdf_files:
            logger.warning("No PDF files found.")
            return

        documents = []
        for pdf_file in pdf_files:
            logger.info(f"Loading {pdf_file}...")
            try:
                # [应用修改 1]: 使用 PDFPlumberLoader
                loader = PDFPlumberLoader(pdf_file)
                docs = loader.load()
                documents.extend(docs)
                logger.info(f"Loaded {len(docs)} pages from {pdf_file}")
            except Exception as e:
                logger.error(f"Error loading {pdf_file}: {e}")
                continue

        if not documents:
            logger.warning("No documents were loaded. Exiting.")
            return

        logger.info(f"Loaded {len(documents)} pages in total.")

        # Split documents into chunks
        logger.info("Splitting documents into chunks...")
        # [修改点 2]: 增加中文标点作为分隔符，防止一句话被从中间截断
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150,  # 稍微增加一点重叠，保留更多上下文
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )
        chunks = text_splitter.split_documents(documents)
        logger.info(f"Created {len(chunks)} text chunks.")

        # Initialize DashScope Embeddings
        logger.info("Initializing DashScope Embeddings...")
        try:
            # 显式传入 API Key 更安全
            embeddings = DashScopeEmbeddings(
                model="text-embedding-v2",
                dashscope_api_key=dashscope_api_key
            )
        except Exception as e:
            logger.error(f"Error initializing embeddings: {e}")
            raise

        # Create and save FAISS index
        logger.info("Generating embeddings and building FAISS index...")
        try:
            vectorstore = FAISS.from_documents(chunks, embeddings)
        except Exception as e:
            logger.error(f"Error building FAISS index: {e}")
            raise

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(index_path) if os.path.dirname(index_path) else '.', exist_ok=True)

        logger.info(f"Saving vectorstore to {index_path}...")
        try:
            vectorstore.save_local(index_path)
        except Exception as e:
            logger.error(f"Error saving vectorstore: {e}")
            raise

        logger.info("Data processing completed successfully!")
    except Exception as e:
        logger.error(f"Error processing documents: {e}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process PDFs and create FAISS vector database.")
    parser.add_argument("--data_dir", type=str, default="data", help="Directory containing PDF files.")
    parser.add_argument("--index_path", type=str, default="faiss_index", help="Path to save the FAISS index.")
    args = parser.parse_args()

    try:
        process_documents(args.data_dir, args.index_path)
    except Exception as e:
        logger.error(f"Failed to process documents: {e}")
        exit(1)