import streamlit as st
import os
from app import agent


st.title("Autonomous Resume Optimizer")

# 1. Create the upload button in the UI
uploaded_file = st.file_uploader("Upload candidate resume", type=["pdf", "docx"])

if uploaded_file is not None:
    # 2. Save the uploaded file temporarily to get a file path
    temp_path = os.path.join("tempDir", uploaded_file.name)
    os.makedirs("tempDir", exist_ok=True)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    st.success(f"Uploaded: {uploaded_file.name}")

    # 3. Target Job Input
    target_job = st.text_input("What is the target job role?")

    if st.button("Optimize Resume"):
        # 4. Dynamically build your 'content' prompt using the temporary file path
        content = f"""
        Resume File Path: "{temp_path}"
        Target Job: {target_job}

        Use your parse_resume tool to extract the text from the file path above. 
        Then, analyze the candidate's skills against the target job and suggest 3 optimization improvements.
        """
        
        # 5. Invoke your agent
        st.write("Running agent optimization...")
        result = agent.invoke({"messages": [{"role": "user", "content": content}]})
        
        # 6. Display the final result in the UI
        st.subheader("Optimization Results")
        st.write(result["messages"][-1].content)
