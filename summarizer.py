import PyPDF2
import os
import openai

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def extract_text_from_pdf(file_like):
    reader = PyPDF2.PdfReader(file_like)
    parts = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        parts.append(txt)
    return "\n".join(parts)

def chunk_text(text, max_chars=1000):
    paragraphs = [p for p in text.split("\n") if p.strip()]
    chunks = []
    current = ""
    for p in paragraphs:
        if len(current) + len(p) + 1 <= max_chars:
            current += ("\n" + p) if current else p
        else:
            if current:
                chunks.append(current)
            if len(p) > max_chars:
                for i in range(0, len(p), max_chars):
                    chunks.append(p[i:i+max_chars])
                current = ""
            else:
                current = p
    if current:
        chunks.append(current)
    return chunks

def local_summarizer(text):
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    top = sentences[:4]
    return " ".join(top)

def summarize_chunk(chunk):
    if not OPENAI_API_KEY:
        return "**Local summary:** " + local_summarizer(chunk)

    openai.api_key = OPENAI_API_KEY
    prompt = f"Summarize this text in 3-4 sentences:\n\n{chunk}"

    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Summarize text clearly and concisely."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=250
        )
        return resp['choices'][0]['message']['content'].strip()
    except:
        return "**Fallback (API failed):** " + local_summarizer(chunk)
