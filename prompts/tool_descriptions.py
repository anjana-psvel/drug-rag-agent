RETRIEVER_TOOL_DESCRIPTION = """
ALWAYS call this tool FIRST before any other tool, for every single drug-related query without exception.
This tool searches a local vector database of pharmaceutical PDF documents including prescribing information,
clinical trial data, drug monographs, and treatment guidelines.

Use this tool to find:
- Drug indications, contraindications, and warnings
- Dosing information and administration guidelines
- Side effects and adverse reactions
- Mechanism of action and pharmacokinetics
- Clinical study results and efficacy data

After calling this tool:
- If the result contains clear, relevant information about the drug → use it to answer
- If the result is empty, vague, or does not mention the drug by name → you MUST immediately call the web search tool
- If the result is partially useful but lacks detail → call the web search tool to supplement
"""

TAVILY_TOOL_DESCRIPTION = """
ONLY call this tool after you have already called search_drug_documents and found the local results
to be empty, insufficient, or not mentioning the drug by name.
This tool performs a live web search and returns current pharmaceutical information from the internet.

Use this tool when:
- The local document search returned no results for the drug
- The local documents do not contain enough clinical detail to answer the query
- The query is about recent drug approvals, updated guidelines, or post-market data
- The drug is not present in the local knowledge base at all

Never call this tool first. It is always a fallback to local document search.
"""