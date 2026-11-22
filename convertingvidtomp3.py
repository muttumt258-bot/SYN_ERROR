import os
import subprocess

videos=os.listdir("videos")
for i in videos:
    num=i.split("#")[1].split()[0]
    name_file=i.split(" ｜")[0]
    subprocess.run(["ffmpeg","-i",f"videos/{i}",f"audios/{num}_{name_file}.mp3"])
    

