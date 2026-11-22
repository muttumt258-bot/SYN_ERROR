import whisper
import json
import os
import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Running Whisper on: {device}")
model = whisper.load_model("large-v2",device=device)

audios=os.listdir("audios")
for audio in audios:
    if "_" in audio:
        num=audio.split("_")[0]
        name=audio.split("_")[1][:-4]

        result=model.transcribe(audio=f"audios/{audio}",
                                language="en",
                                task="translate",
                                word_timestamps=False)
        
        with open(f"jsons/{audio[:-4]}.json","w") as f:
            chunks=[]
            for chunk in result["segments"]:
                chunks.append({"number":num,"title":name,"start":chunk["start"],"end":chunk["end"],"text":chunk["text"]})
            
            my_chunks={"chunks":chunks,"text":result["text"]}

            json.dump(my_chunks,f)
