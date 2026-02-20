from fastapi import UploadFile, HTTPException
import os

from app.services.ai_service import analyze_code_with_groq


# --------------------------------
# ALLOWED FILE TYPES
# --------------------------------
ALLOWED_EXTENSIONS = {
    ".py": "python",
    ".java": "java",
    ".cpp": "cpp",
    ".c": "c",
    ".js": "javascript",
    ".ts": "typescript"
}


# --------------------------------
# FILE EXTRACTION
# --------------------------------
async def extract_code_from_file(uploaded_file: UploadFile):

    filename = uploaded_file.filename
    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    file_bytes = await uploaded_file.read()

    try:
        code_text = file_bytes.decode("utf-8").strip()
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="File encoding not supported"
        )

    language = ALLOWED_EXTENSIONS[extension]

    return code_text, language


# --------------------------------
# CHUNKING FUNCTION
# --------------------------------
def chunk_code(code_text: str, chunk_size: int = 200):

    lines = code_text.split("\n")
    chunks = []

    for i in range(0, len(lines), chunk_size):
        chunk = "\n".join(lines[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


# --------------------------------
# ANALYZE EACH CHUNK
# --------------------------------
async def analyze_chunks(chunks, language):

    results = []

    for chunk in chunks:
        review = analyze_code_with_groq(chunk, language)
        results.append(review)

    return results


# --------------------------------
# AGGREGATE FINAL REVIEW
# --------------------------------
def aggregate_reviews(chunk_reviews):

    combined_reviews = "\n".join(str(r) for r in chunk_reviews)

    aggregation_prompt = f"""
    You are a senior software engineer.

    Multiple partial code reviews are given below.

    Combine them into ONE final structured review.

    Reviews:
    {combined_reviews}

    Return final structured JSON review.
    """

    final_review = analyze_code_with_groq(
        aggregation_prompt,
        "text"
    )

    return final_review


# --------------------------------
# MAIN PROCESS FUNCTION
# --------------------------------
async def process_code(uploaded_file: UploadFile):

    # 1️⃣ Extract code
    code_text, language = await extract_code_from_file(uploaded_file)

    # 2️⃣ Length Decision
    LENGTH_THRESHOLD = 2000

    if len(code_text) > LENGTH_THRESHOLD:

        # --- Chunk Workflow ---
        chunks = chunk_code(code_text)

        chunk_reviews = await analyze_chunks(chunks, language)

        final_review = aggregate_reviews(chunk_reviews)

        return {
            "chunked": True,
            "total_chunks": len(chunks),
            "analysis": final_review
        }

    else:
        # --- Direct Review ---
        result = analyze_code_with_groq(code_text, language)

        return {
            "chunked": False,
            "analysis": result
        }