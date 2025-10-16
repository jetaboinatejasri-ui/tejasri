import streamlit as st
import requests

# === Setup Hugging Face Inference API ===
API_URL = "https://api-inference.huggingface.co/models/ibm/ibm-3.2-2b-instruct"
HF_TOKEN = "your_huggingface_token_here"  # Replace with your token
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

# === Streamlit Page Config ===
st.set_page_config(page_title="Personal Finance Chatbot", layout="centered")

# === App State ===
if "messages" not in st.session_state:
    st.session_state.messages = []

# === Sidebar Settings ===
st.sidebar.title("🧠 Chatbot Settings")
user_type = st.sidebar.selectbox("Select User Type", ["Student", "Professional"])
st.sidebar.markdown("Customize the chatbot experience based on who you are!")

# === Model Prompt Function ===
def query_model(prompt):
    payload = {
        "inputs": prompt,
        "parameters": {
            "temperature": 0.7,
            "max_new_tokens": 512
        }
    }
    try:
        response = requests.post(API_URL, headers=HEADERS, json=payload)
        response.raise_for_status()
        output = response.json()
        if isinstance(output, list) and "generated_text" in output[0]:
            return output[0]["generated_text"]
        elif isinstance(output, dict) and "error" in output:
            return f"❌ Error: {output['error']}"
        return "⚠️ Unexpected response format."
    except Exception as e:
        return f"❌ Request failed: {str(e)}"

# === System Prompt Prefix ===
def build_prompt(user_message, user_type):
    tone = "simplified and friendly" if user_type == "Student" else "professional and detailed"
    return f"""You are a financial advisor chatbot providing {tone} advice.

User Type: {user_type}
User Question: {user_message}

Respond clearly, focusing on savings, taxes, investments, budget summaries, and spending tips.
"""

# === Chat UI ===
st.title("💬 Personal Finance Chatbot")
st.markdown("Ask me about your finances – savings, taxes, investments, budgets & more!")

user_input = st.text_input("Type your question here...", placeholder="e.g., How can I save more as a student?")

if user_input:
    # Show user message
    st.session_state.messages.append(("user", user_input))
    prompt = build_prompt(user_input, user_type)

    # Query model
    with st.spinner("Thinking..."):
        bot_response = query_model(prompt)

    st.session_state.messages.append(("bot", bot_response))

# === Display Chat ===
for role, msg in reversed(st.session_state.messages):
    if role == "user":
        st.chat_message("user").markdown(msg)
    else:
        st.chat_message("assistant").markdown(msg)

