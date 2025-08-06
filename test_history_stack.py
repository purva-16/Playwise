from backend.models.song import Song  # Your existing class
from backend.models.history_stack import OptimizedHistoryStack

# Initialize history
history = OptimizedHistoryStack(max_size=100)

# Create song using your Song class
song = Song(1, "Bohemian Rhapsody", "Queen", 355, 
           genre="Rock", rating=5.0, release_year=1975)

# Add to history - automatically tracks plays, timestamps, etc.
history.push_played_song(song)

# Undo functionality
last_song = history.undo_last_play()