from flask import Flask, render_template, request, jsonify
import os
from rag_engine import add_pdf, search
import openai  # Classic import style

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 🔑 Add your OpenAI API key here
openai.api_key = "YOUR_OPENAI_API_KEY"

chat_history = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["pdf"]
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    add_pdf(path)
    return jsonify({"message": "PDF added to knowledge base"})

@app.route("/ask", methods=["POST"])
def ask():
    global chat_history
    question = request.json["question"]

    # Search top 3 relevant chunks
    results = search(question)
    context = "\n".join([r["text"] for r in results])
    sources = list(set([r["source"] for r in results]))

    # Prompt to send to OpenAI
    prompt = f"""
Answer the question using the context below.

Context:
{context}

Question:
{question}
"""

    # Classic OpenAI Chat API call
    completion = openai.ChatCompletion.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    answer = completion.choices[0].message.content

    chat_history.append({
        "question": question,
        "answer": answer
    })

    return jsonify({
        "answer": answer,
        "sources": sources
    })

@app.route("/history")
def history():
    return jsonify(chat_history)

if __name__ == "__main__":
    app.run(debug=True)