import os
import yt_dlp

os.makedirs("videos", exist_ok=True)

# Official MIT 6.034 Artificial Intelligence Playlist
MIT_AI_PLAYLIST = "https://www.youtube.com/playlist?list=PLUl4u3cNGP63gFHB6xb-kVBiQHYe_4hSi"

ydl_opts = {
    'outtmpl': 'videos/%(title)s.%(ext)s',
    # Downloads 18 or best standard combined MP4 (ideal for audio extraction)
    'format': '18/best[ext=mp4]/best',
    'ignoreerrors': True,
    'nopart': False,
    # Download lectures 1 through 6 (Introduction, Rule-based systems, Search, A*, Games)
    'playlist_items': '1-6',
    'extractor_args': {
        'youtube': {
            'player_client': ['android', 'web']
        }
    },
}

print("=== Starting Part 1: Core Search & Agents ===")
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([MIT_AI_PLAYLIST])
print("=== Part 1 Complete ===")