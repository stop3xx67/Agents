from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from tools import text_search, calculator, read_local_file


load_dotenv()

def create_llm_client():
    client = ChatOpenAI(
        model="gpt-6-luna",
        use_responses_api=True
    )
    
    return client.bind_tools([text_search, calculator, read_local_file])