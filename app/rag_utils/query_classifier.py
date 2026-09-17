import os
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
import os
import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Use a valid and supported model name
client = genai.GenerativeModel("gemini-2.5-flash-lite")


def detect_query_type_llm(question: str) -> str:
    prompt = f"""
You are a classifier that decides if a user's question should be handled by structured SQL query logic or by unstructured document search (RAG).

If the question contains terms related to **structured data analysis** (e.g., "average", "sum", "total", "count", "how many", "filter", "greater than", "less than", "top 5", "group by", "details of employee" etc.), classify it as:

→ "SQL"

If the question is more about general understanding, summarization, definitions, or cannot be answered from structured tabular data, classify it as:
If question is about summary of a document, process etc classify it as
→ "RAG"

Respond with only one word: either **SQL** or **RAG**.

Here is the question:

"{question}"

Answer:
    """

    try:
        chat_session = client.start_chat(history=[])
        response = chat_session.send_message(prompt)
        res = response.text.strip().upper()
        if "SQL" in res:
            return "SQL"
        return "RAG"
    except Exception as e:
        print(f"Fallback classifier triggered: {e}")
        sql_keywords = ["average", "sum", "total", "count", "how many", "filter", "table", "csv", "list employees"]
        if any(kw in question.lower() for kw in sql_keywords):
            return "SQL"
        return "RAG"
