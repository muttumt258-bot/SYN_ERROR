import requests
import os
import json
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import joblib

def create_embedding(text_list, batch_size=200):

    all_embeddings = []
    for i in range(0, len(text_list), batch_size):
        batch = text_list[i : i + batch_size]
        r = requests.post("http://localhost:11434/api/embed", json={
            "model": "bge-m3",
            "input": batch
        })
        all_embeddings.extend(r.json()["embeddings"])

    return all_embeddings


def merge_chunks(chunks, window=10, stride=5):#stride we are using to even pit overlapping parts as well
    merged = []
    for i in range(0, len(chunks), stride):
        group = chunks[i:i + window]
        if not group:
            break
        merged.append({
            "number": group[0]["number"],
            "title": group[0]["title"],
            "start": group[0]["start"],
            "end": group[-1]["end"],
            "text": " ".join(c["text"].strip() for c in group),
        })
    return merged

jsons = os.listdir("jsons")  
my_dicts = []
chunk_id = 0

for json_file in jsons:
    with open(f"jsons/{json_file}") as f:
        content = json.load(f)
    print(f"Creating Embeddings for {json_file}")
    merge=merge_chunks(content["chunks"])
    embeddings = create_embedding([c['text'] for c in merge])
       
    for i, chunk in enumerate(merge):
        chunk['chunk_id'] = chunk_id
        chunk['embedding'] = embeddings[i]
        chunk_id += 1
        my_dicts.append(chunk) 

df = pd.DataFrame.from_records(my_dicts)
joblib.dump(df,'embeddings.joblib')
