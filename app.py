import streamlit as st
from agent import chat
from config import DEFAULT_USER_ID
from ingestion import ingest_pdf
from config import DATA_DIR
from pathlib import Path


st.set_page_config(
    page_title="Drug Informatio Agent",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("💊 Drug Information Agent")
st.caption("Ask me anything about pharmaceutical drugs — I search local documents and the web.")

with st.sidebar:
    st.header("Upload documents")
    # The 'accept_multiple_files' argument is the key here
    pdf_docs = st.file_uploader(
        "Upload your PDFs", 
        type="pdf", 
        accept_multiple_files=True
    )
    
    if st.button("Process"):
        if pdf_docs:
            for pdf_file in pdf_docs:
                # 1. save each file
                save_path = Path(DATA_DIR) / pdf_file.name
                with open(save_path, "wb") as f:
                    f.write(pdf_file.getbuffer())
                
                # 2. run ingestion
                with st.spinner(f"Ingesting {pdf_file.name}..."):
                    result = ingest_pdf(str(save_path))
                
                # 3. show result per file
                if result == "already ingested":
                    st.warning(f"{pdf_file.name} is already in the knowledge base.")
                elif result == "Indexing is done.":
                    st.success(f"{pdf_file.name} successfully added!")
        else:
            st.warning("Please upload at least one PDF.")


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Ask about any drug..."):

    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # call agent with spinner
    with st.spinner("Searching..."):
        response = chat(query=prompt, user_id=DEFAULT_USER_ID)

     # display assistant response
    with st.chat_message("assistant"):
        st.markdown(response)
    
    # save to history
    st.session_state.messages.append({"role": "assistant", "content": response})
    # st.session_state.messages.append({"role": "assistant", "content": response})