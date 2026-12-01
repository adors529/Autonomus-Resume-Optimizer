import streamlit as st
import os
import re
from app import agent

st.set_page_config(page_title="Autonomous Resume Optimizer", layout="wide")
st.title("🎯 Autonomous Resume Optimizer")

# 1. Create the upload button in the UI
uploaded_file = st.file_uploader("Upload candidate resume", type=["pdf", "docx"])

if uploaded_file is not None:
    # 2. Save the uploaded file temporarily to get a file path
    temp_path = os.path.join("tempDir", uploaded_file.name)
    os.makedirs("tempDir", exist_ok=True)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success(f"📁 Uploaded: {uploaded_file.name}")

    # 3. Target Job Input
    target_job = st.text_input(
        "What is the target job role?", placeholder="e.g. Senior Python Developer"
    )

    if st.button("Optimize Resume", type="primary"):
        # 4. Dynamically build your 'content' prompt using the temporary file path
        content = f"""
        Resume File Path: "{temp_path}"
        Target Job: {target_job}

        Use your parse_resume tool to extract the text from the file path above. 
        Then, calculate the current resume score and target potential score out of 100 based on the job alignment guidelines.
        Finally, suggest 3 optimization improvements.
        """

        # 5. Invoke your agent
        with st.spinner("Analyzing profile structure and extracting details..."):
            result = agent.invoke({"messages": [{"role": "user", "content": content}]})

        # Extract full response text
        agent_response = result["messages"][-1].content

        # 6. Parse scores from response text using Regular Expressions
        initial_score_match = re.search(
            r"\[INITIAL_SCORE:\s*(\d+)/100\]", agent_response
        )
        potential_score_match = re.search(
            r"\[POTENTIAL_SCORE:\s*(\d+)/100\]", agent_response
        )

        initial_score = (
            int(initial_score_match.group(1)) if initial_score_match else None
        )
        potential_score = (
            int(potential_score_match.group(1)) if potential_score_match else None
        )

        # 7. Display Scores side-by-side using Streamlit columns and progress metrics
        st.subheader("📊 Resume Strength Metrics")
        col1, col2 = st.columns(2)

        with col1:
            if initial_score is not None:
                st.metric(label="Current Resume Score", value=f"{initial_score} / 100")
                st.progress(initial_score / 100)
            else:
                st.warning("Could not calculate current score.")

        with col2:
            if potential_score is not None:
                delta = potential_score - initial_score if initial_score else 0
                st.metric(
                    label="Potential Score (After Changes)",
                    value=f"{potential_score} / 100",
                    delta=f"+{delta} points improvement",
                )
                st.progress(potential_score / 100)
            else:
                st.warning("Could not calculate potential score.")

        st.divider()

        # 8. Clean up visual score bracket text tags from main display text so it looks professional
        clean_report = re.sub(r"\[INITIAL_SCORE:.*?\]", "", agent_response)
        clean_report = re.sub(r"\[POTENTIAL_SCORE:.*?\]", "", clean_report).strip()

        # 9. Display the clear optimization breakdown report
        st.subheader("💡 Tailored Optimization Plan")
        st.markdown(clean_report)

        # Clean up the temporary file after running
        if os.path.exists(temp_path):
            os.remove(temp_path)
