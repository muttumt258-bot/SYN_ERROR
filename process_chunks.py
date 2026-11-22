import pandas as pd
import requests
import numpy as np
import joblib
from sklearn.metrics.pairwise import cosine_similarity

def create_embedding(text_list):

    r = requests.post("http://localhost:11434/api/embed", json={
        "model": "bge-m3",
        "input": text_list
    })
    return r.json()["embeddings"]


def inference(text_input):
     r = requests.post("http://localhost:11434/api/generate", json={
            "model": "gpt-oss:20b",
            "prompt": text_input,
            "stream":False
        })
     response=r.json()
     print(response)
     return response


df=joblib.load('embeddings.joblib')
question_asked=input("enter the question that u want to ask")
embedding_question=create_embedding(question_asked)
similarities=cosine_similarity(np.vstack(df["embedding"].values),embedding_question).flatten()
top_index=3
top_chunks_index=np.argsort(similarities)[::-1][0:top_index]
top_chunks=df.loc[top_chunks_index]
new_top_chunks=top_chunks[["title","start","end","text"]]
prompt=f'''I am teaching AI course. Here are video subtitle chunks (times are mm:ss):

{top_chunks[["title", "number", "start", "end", "text"]].to_json(orient="records")}
---------------------------------
"{question_asked}"
User asked this question related to the video chunks, you have to answer in a human way (dont mention the above format, its just for you) where and how much content is taught in which video (in which video and at what timestamp) and guide the user to go to that particular video. If user asks unrelated question, tell him that you can only answer questions related to the course
'''
print(inference(prompt)['response'])