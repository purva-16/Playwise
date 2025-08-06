#!/usr/bin/env python3
"""
Playlist Engine Integration Test with Sample Data
Tests playlist operations with real song data
"""

from backend.models.song import load_sample_songs
from backend.models.playlist import PlaylistEngine


def test_playlist_integration():
    """Test playlist engine with sample song data"""
    print("🎵 PlayWise Playlist Integration Test")
    print("=" * 50)
    
    # Load sample songs
    print("Loading sample songs...")
    songs = load_sample_songs("data/sample_songs.json")
    print(f"✅ Loaded {len(songs)} songs")
    
    # Create playlist with first 10 songs
    print("\nCreating playlist with first 10 songs...")
    playlist = PlaylistEngine("Integration Test Playlist")
    
    for i in range(min(10, len(songs))):
        playlist.add_song(songs[i])
    
    # Display playlist
    playlist.print_playlist()
    
    # Test core operations
    print(f"\n🔧 Testing Core Operations:")
    print(f"Playlist length: {len(playlist)}")
    print(f"Is empty: {playlist.is_empty()}")
    print(f"Total duration: {playlist.get_total_duration_formatted()}")
    
    # Test access operations
    print(f"\n📍 Testing Access Operations:")
    print(f"First song: {playlist[0]}")
    print(f"Middle song: {playlist[len(playlist)//2]}")
    print(f"Last song: {playlist[-1]}")
    
    # Test insertion
    print(f"\n➕ Testing Insertion:")
    if len(songs) > 10:
        new_song = songs[10]
        print(f"Inserting '{new_song.title}' at index 3...")
        playlist.insert_song(3, new_song)
        print(f"New length: {len(playlist)}")
    
    # Test deletion
    print(f"\n➖ Testing Deletion:")
    deleted_song = playlist.delete_song(5)
    print(f"Deleted: {deleted_song}")
    print(f"New length: {len(playlist)}")
    
    # Test reversal
    print(f"\n🔄 Testing Reversal:")
    print("Before reversal:")
    for i, song in enumerate(list(playlist)[:3]):
        print(f"  {i}: {song.title}")
    
    playlist.reverse_playlist()
    print("After reversal:")
    for i, song in enumerate(list(playlist)[:3]):
        print(f"  {i}: {song.title}")
    
    # Test move operation
    print(f"\n↔️  Testing Move Operation:")
    playlist.move_song(0, 2)
    print("After moving song from index 0 to 2:")
    for i, song in enumerate(list(playlist)[:4]):
        print(f"  {i}: {song.title}")
    
    # Test search operations
    print(f"\n🔍 Testing Search Operations:")
    first_song = playlist[0]
    found_index = playlist.find_song(first_song.id)
    print(f"Searching for song ID {first_song.id}: found at index {found_index}")
    
    title_index = playlist.find_song_by_title(first_song.title)
    print(f"Searching for '{first_song.title}': found at index {title_index}")
    
    # Test serialization
    print(f"\n📄 Testing Serialization:")
    playlist_dict = playlist.to_dict()
    print(f"Serialized keys: {list(playlist_dict.keys())}")
    print(f"Metadata - Name: {playlist_dict['name']}")
    print(f"Metadata - Songs: {playlist_dict['size']}")
    print(f"Metadata - Duration: {playlist_dict['total_duration_formatted']}")
    
    # Test performance with larger dataset
    print(f"\n⚡ Testing Performance:")
    large_playlist = PlaylistEngine("Performance Test")
    
    # Add 50 songs
    import time
    start_time = time.time()
    for i in range(min(50, len(songs))):
        large_playlist.add_song(songs[i])
    add_time = time.time() - start_time
    
    print(f"Added 50 songs in {add_time:.4f} seconds")
    print(f"Average add time: {add_time/50:.6f} seconds per song")
    
    # Test traversal performance
    start_time = time.time()
    song_count = sum(1 for _ in large_playlist)
    traverse_time = time.time() - start_time
    
    print(f"Traversed {song_count} songs in {traverse_time:.4f} seconds")
    
    # Test memory efficiency
    import sys
    playlist_size = sys.getsizeof(large_playlist)
    avg_song_size = playlist_size / len(large_playlist) if large_playlist else 0
    print(f"Playlist memory usage: {playlist_size} bytes")
    print(f"Average per song: {avg_song_size:.2f} bytes")
    
    print(f"\n✅ Integration test completed successfully!")
    return playlist


if __name__ == "__main__":
    try:
        playlist = test_playlist_integration()
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()