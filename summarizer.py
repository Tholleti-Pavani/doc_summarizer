import os
import re
import requests
from dotenv import load_dotenv
import PyPDF2
import docx

# Load environment variables
load_dotenv()

HF_TOKEN = os.getenv("HF_API_KEY")

API_URL = "https://router.huggingface.co/hf-inference/models/facebook/bart-large-cnn"

headers = {
    "Authorization": f"Bearer {HF_TOKEN}"
}


# ===============================
# TEXT CLEANING FUNCTION
# ===============================
def clean_text(text):

    # Normalize quotes
    text = text.replace("’", "'").replace("‘", "'")
    text = text.replace("“", '"').replace("”", '"')

    # Fix broken words like "f or" → "for"
    text = re.sub(r"\b([a-zA-Z])\s+([a-zA-Z])\b", r"\1\2", text)

    # Fix broken hyphen words like "low -power"
    text = re.sub(r"\s-\s", "-", text)

    # Remove excessive spaces
    text = re.sub(r"\s+", " ", text)

    # Remove keyword sections (common in research papers)
    text = re.sub(r"(?i)keywords\s*:?.*", "", text)

    # Remove multiple quotes
    text = re.sub(r"[\"']{2,}", '"', text)

    return text.strip()


# ===============================
# TEXT EXTRACTION FUNCTION
# ===============================
def extract_text(file):
    filename = file.filename.lower()

    try:
        if filename.endswith(".pdf"):
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return clean_text(text)

        elif filename.endswith(".docx"):
            document = docx.Document(file)
            text = "\n".join([para.text for para in document.paragraphs])
            return clean_text(text)

        elif filename.endswith(".txt"):
            text = file.read().decode("utf-8")
            return clean_text(text)

        else:
            return "Unsupported file format."

    except Exception as e:
        return f"Error extracting text: {str(e)}"


# ===============================
# SUMMARIZATION FUNCTION
# ===============================
def summarize_text(text):

    if not text or len(text.strip()) == 0:
        return "No text found to summarize."

    word_count = len(text.split())

    try:
        # If document is small → summarize directly
        if word_count < 800:

            payload = {
                "inputs": text[:3000],
                "parameters": {
                    "max_length": 250,
                    "min_length": 100,
                    "do_sample": False
                }
            }

            response = requests.post(API_URL, headers=headers, json=payload)
            result = response.json()

            if "error" in result:
                return f"API Error: {result['error']}"

            return result[0]["summary_text"]

        # If large document → use chunking
        chunk_size = 700
        summaries = []

        for i in range(0, len(text), chunk_size):
            chunk = text[i:i + chunk_size]

            if len(chunk.strip()) < 100:
                continue

            payload = {
                "inputs": chunk,
                "parameters": {
                    "max_length": 180,
                    "min_length": 80,
                    "do_sample": False
                }
            }

            response = requests.post(API_URL, headers=headers, json=payload)
            result = response.json()

            if "error" in result:
                return f"API Error: {result['error']}"

            summaries.append(result[0]["summary_text"])

        combined_summary = " ".join(summaries)

        final_payload = {
            "inputs": combined_summary[:3000],
            "parameters": {
                "max_length": 400,
                "min_length": 200,
                "do_sample": False
            }
        }

        final_response = requests.post(API_URL, headers=headers, json=final_payload)
        final_result = final_response.json()

        return final_result[0]["summary_text"]

    except Exception as e:
        return f"Unexpected Error: {str(e)}"
# API_URL = "https://router.huggingface.co/hf-inference/models/facebook/bart-large-cnn"
