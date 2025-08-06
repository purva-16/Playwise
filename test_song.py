# test_song_integration.py
from backend.models.song import load_sample_songs

# Load your generated sample songs
songs = load_sample_songs("data/sample_songs.json")
print(f"Loaded {len(songs)} songs successfully!")

# Test first song
if songs:
    first_song = songs[0]
    print(f"First song: {first_song}")
    print(f"Serialized: {first_song.to_dict()}")