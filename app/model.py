import os
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain.chat_models import init_chat_model
from database_connect import DatabaseConnector

# --- API key ---
os.environ["GOOGLE_API_KEY"] = "AIzaSyArw_yFn6u21fFjDBR4vz1IyIlpXGJCXZQ"

# --- Init model ---
llm = init_chat_model("gemini-2.0-flash", model_provider="google_genai")


# === Setup Database and LLM ===
def data_base_connect(db_type, db_path=None, user=None, password=None, host=None, port=None, db_name=None):
    """Connect to DB and return SQLDatabase instance."""
    connector = DatabaseConnector(
        db_type=db_type,
        db_path=db_path,
        user=user,
        password=password,
        host=host,
        port=port,
        db_name=db_name
    )
    return connector.connect()


# === Structured Output Schema ===
class QueryOutput(BaseModel):
    query: str = Field(..., description="Syntactically valid SQL query.")


# === Main function ===
def write_query_and_execute(question: str, db: SQLDatabase):
    # Get table info dynamically
    available_tables = ", ".join(db.get_usable_table_names())
    table_info = db.get_table_info()

    system_message = f"""
    You are an AI assistant. Convert the user's natural language question into a syntactically correct SQL query.
    Only return the SQL query, nothing else.
    Use the following SQL dialect: {db._engine.dialect.name}.
    Available tables and schema:
    {table_info}
    """

    user_prompt = "Question: {input}"

    query_prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_message),
        ("user", user_prompt)
    ])

    # Fill prompt
    prompt = query_prompt_template.invoke({
        "dialect": db._engine.dialect.name,
        "input": question,
    })

    structured_llm = llm.with_structured_output(QueryOutput)
    result = structured_llm.invoke(prompt)

    generated_query = result.query
    print("Generated SQL:", generated_query)

    try:
        sql_result = db.run(generated_query)
        return {"result": sql_result, "query": generated_query}
    except Exception as e:
        return {"error": str(e), "query": generated_query}
