import PyPDF2
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

texts = []
sources = []
index = None


def extract_text(pdf_path):

    text = ""

    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            content = page.extract_text()

            if content:
                text += content

    return text


def split_chunks(text, size=500):

    chunks = []

    for i in range(0, len(text), size):
        chunks.append(text[i:i+size])

    return chunks


def add_pdf(pdf_path):

    global texts, sources, index

    text = extract_text(pdf_path)

    chunks = split_chunks(text)

    embeddings = model.encode(chunks)

    if index is None:

        dimension = embeddings.shape[1]

        index = faiss.IndexFlatL2(dimension)

    index.add(np.array(embeddings))

    texts.extend(chunks)

    sources.extend([pdf_path]*len(chunks))


def search(query, k=3):

    global texts, index

    query_vector = model.encode([query])

    D, I = index.search(np.array(query_vector), k)

    results = []

    for i in I[0]:

        results.append({
            "text": texts[i],
            "source": sources[i]
        })

    return results