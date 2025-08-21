import streamlit as st 
import time
import requests

st.set_page_config(page_title="RAG Chatbot", layout="wide")

API_URL = "http://localhost:8000"

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

st.title("💬 RAG Chatbot")
st.caption("Ask questions based on your uploaded PDF")

uploaded_file = st.file_uploader("📄 Upload a PDF", type=["pdf"])
if uploaded_file is not None:
    if st.button("Process PDF"):
        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
        with st.spinner("Uploading and processing..."):
            response = requests.post(f"{API_URL}/upload", files=files)
            if response.status_code == 200:
                data = response.json()
                st.session_state.session_id = data["session_id"]
                st.session_state.chat_history = []
                st.success("✅ PDF processed! Start chatting below.")
            else:
                st.error(f"Upload failed: {response.text}")

# Display chat history
if st.session_state.session_id:
    for chat in st.session_state.chat_history:
        with st.chat_message("user"):
            st.markdown(chat["question"])
        with st.chat_message("assistant"):
            st.markdown(chat["answer"] if chat["answer"] else "⏳ Thinking...")

    # Input box
    prompt = st.chat_input("Type your question...")
    if prompt:
        # Step 1: Show the question immediately
        st.session_state.chat_history.append({"question": prompt, "answer": None})
        st.session_state.pending_question = prompt
        st.rerun()

    # Step 2: If there's a pending question, fetch the answer
    if st.session_state.pending_question:
        payload = {"session_id": st.session_state.session_id, "question": st.session_state.pending_question}
        res = requests.post(f"{API_URL}/ask", json=payload) 

        if res.status_code == 200:
            answer = res.json().get("answer", "No answer.")
        else:
            answer = f"Error: {res.text}"

        st.session_state.chat_history[-1]["answer"] = answer
        st.session_state.pending_question = None
        st.rerun()
else:
    st.info("📥 Upload a PDF to begin chatting.")