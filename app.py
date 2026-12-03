from flask import Flask,request,jsonify,render_template,send_from_directory
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import requests
import joblib
import os
app=Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

def create_embedding(text_list):
        r = requests.post("http://localhost:11434/api/embed", json={
            "model": "bge-m3",
            "input": text_list
        })
        return r.json()["embeddings"]


df=joblib.load('embeddings.joblib')

def get_top_chunks(question,k=5):
    q_embed=create_embedding(question)
    cosine_sim=cosine_similarity(np.vstack(df["embedding"]),q_embed).flatten()
    top_idx=np.argsort(cosine_sim)[::-1][0:k]

    results=[]
    for idx in top_idx:
        row = df.iloc[idx]
        results.append({
            "chunk_id": int(row["chunk_id"]),
            "number": str(row["number"]),
            "title": row["title"],
            "start": float(row["start"]),
            "end": float(row["end"]),
            "start_fmt": f"{int(row['start']) // 60}:{int(row['start']) % 60:02d}",
            "score": float(cosine_sim[idx]),
            "snippet": row["text"][:200],
        })
    return results

@app.post("/search")
def search():
    data=request.get_json(silent=True) or {}
    question=data.get("question","").strip()

    if not question:
        return jsonify(error="question is required"),400

    try:
         results=get_top_chunks(question,k=5)
    except requests.RequestException as e:
         return jsonify(error=f"embedding service failed: {e}"), 502
    return jsonify(results=results)

VIDEO_MAP = {}
for f in os.listdir("videos"):
    if "#" in f:
        VIDEO_MAP[f.split("#")[1].split()[0]] = f

@app.get("/video/<number>")
def video(number):
    filename = VIDEO_MAP.get(number)
    if not filename:
        return jsonify(error="video not found"), 404
    return send_from_directory("videos", filename)

def fmt(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


@app.post("/explain")
def explain():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    ids = data.get("chunk_ids", [])

    if not question or not ids:
        return jsonify(error="question and chunk_ids are required"), 400

    chunks = df[df["chunk_id"].isin(ids)].copy()
    chunks["start"] = chunks["start"].apply(fmt)
    chunks["end"] = chunks["end"].apply(fmt)
    chunks_json = chunks[["title", "number", "start", "end", "text"]].to_json(orient="records")

    prompt = f'''I am teaching artificial intelligence course. Here are video subtitle chunks (times are mm:ss):

{chunks_json}
---------------------------------
"{question}"
Answer in a human way where in the videos this is taught, and guide the user there.
Point to the EARLIEST relevant chunk first. Only use the information in the chunks.
Don't mention the data format. If the question is unrelated to the course, say you can only answer course-related questions.'''

    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "gpt-oss:20b",
            "prompt": prompt,
            "stream": False,
            "keep_alive":"30m",
        })      
    except requests.RequestException as e:
        return jsonify(error=f"LLM service failed: {e}"), 502
    return jsonify(answer=r.json()["response"])

if __name__ == "__main__":
    app.run(debug=True, port=5000)

