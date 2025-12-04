import streamlit as st
from summarizer import extract_text_from_pdf, chunk_text, summarize_chunk
import os

st.set_page_config(page_title="AI Notes Summarizer", layout="centered")

st.title("AI Notes Summarizer — Ready Project")
st.write("Upload a PDF or paste text below. The app will generate a short summary and key bullet points using an LLM (OpenAI) if configured, otherwise a simple local fallback summarizer will be used.")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
text_input = st.text_area("Or paste text here (optional)", height=200)

if st.button("Summarize"):
    if uploaded_file is None and not text_input.strip():
        st.error("Please upload a PDF or paste text to summarize.")
    else:
        if uploaded_file:
            with st.spinner("Extracting text from PDF..."):
                full_text = extract_text_from_pdf(uploaded_file)
        else:
            full_text = text_input

        if not full_text.strip():
            st.error("No text found in the PDF or input.")
        else:
            st.write("**Document length:**", len(full_text), "characters")
            chunks = chunk_text(full_text, max_chars=1200)
            st.write(f"Split into {len(chunks)} chunks for summarization.")
            results = []
            for i,chunk in enumerate(chunks, start=1):
                with st.spinner(f"Summarizing chunk {i}/{len(chunks)}..."):
                    summary = summarize_chunk(chunk)
                results.append(summary)

            # Combine results
            st.header("Combined Summary")
            combined = "\n\n".join(results)
            st.markdown(combined)

            st.header("Short version (1-paragraph)")
            short = " ".join([r.splitlines()[0] if r else "" for r in results[:2]])
            st.write(short)
            
            st.success("Done! You can copy the summary or download the full summary below.")
            st.download_button("Download full summary (.txt)", data=combined, file_name="summary.txt")
