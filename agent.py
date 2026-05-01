from langchain_qdrant import QdrantVectorStore
from langchain_core.tools.retriever import create_retriever_tool
from langchain_tavily import TavilySearch
from langchain_openai import ChatOpenAI
from langchain_ollama import OllamaEmbeddings
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from memory import memory   
from config import (
    QDRANT_URL,
    DRUG_COLLECTION,
    EMBEDDING_MODEL,
    LLM_MODEL,
    TOP_K,
    DEFAULT_USER_ID
)
from prompts.system_prompt import SYSTEM_PROMPT
from prompts.tool_descriptions import TAVILY_TOOL_DESCRIPTION, RETRIEVER_TOOL_DESCRIPTION


embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)

#Connect to your existing Qdrant collection
qdrant = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    url=QDRANT_URL,
    collection_name=DRUG_COLLECTION,
)


retriever = qdrant.as_retriever(search_kwargs={"k": TOP_K})

# create a retriever tool using retriever, give it a description of what it shoudl do.
retriever_tool = create_retriever_tool(
    retriever,
    name="search_drug_documents",
    description=RETRIEVER_TOOL_DESCRIPTION)

# web search tool using tavily
tavily_tool = TavilySearch(
    max_results=3,
    description = TAVILY_TOOL_DESCRIPTION)

# llm = ChatOllama(model=LLM_MODEL, temperature=0.1)

llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.1)

tools = [retriever_tool, tavily_tool]

# agent = create_agent(llm, tools, prompt = SystemMessage(content=SYSTEM_PROMPT))
agent = create_react_agent(llm, tools, prompt=SystemMessage(content=SYSTEM_PROMPT))

def chat(query, user_id=DEFAULT_USER_ID):
    
        # 1. Load relevant memories from mem0
        memories = memory.search(query, filters={"user_id": user_id}, limit = 5)
        memory_context = "\n".join([m["memory"] for m in memories["results"]])

        # 2. Build the input — inject memories into the query context
        full_input = f"Relevant memory:\n{memory_context}\n\nUser query: {query}"

        # 3. Invoke the agent
        response = agent.invoke({"messages": [("user", full_input)]})
        answer = response["messages"][-1].content

        # 4. Save the exchange to mem0
        memory.add(
            [
                {"role": "user", "content": query},
                {"role": "assistant", "content": answer}
            ],
            user_id= user_id
        )

        # 5. Return the answer
        return answer


