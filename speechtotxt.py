import whisper
import json

model = whisper.load_model("large")

result=model.transcribe(audio="audios/output.mp3",language="hi",task="translate")
with open("output.json","w") as f:
    chunks=[]
    for chunk in result["segments"]:
        chunks.append({"start":chunk["start"],"end":chunk["end"],"text":chunk["text"]})
    json.dump(chunks,f)
