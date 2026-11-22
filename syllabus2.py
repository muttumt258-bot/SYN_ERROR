import os
import yt_dlp

os.makedirs("videos", exist_ok=True)

CRASH_COURSE_AI = "https://www.youtube.com/playlist?list=PL8dPuuaLjXtO65LeD2p4_Sb5XQ51par_b"

ydl_opts = {
    'outtmpl': 'videos/%(title)s.%(ext)s',
    'format': '18/best[ext=mp4]/best',
    'ignoreerrors': True,
    'nopart': False,
    # Downloads NLP, Robotics, Multi-Agent, IR, and Ethics episodes
    'playlist_items': '10',
    'extractor_args': {
        'youtube': {
            'player_client': ['android', 'web']
        }
    },
}

print("=== Starting Part 2: Applications, Systems & Ethics ===")
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([CRASH_COURSE_AI])
print("=== Part 2 Complete ===")