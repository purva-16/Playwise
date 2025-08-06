# test_integration.py
from backend.models.history_stack import IntegratedHistoryStack, demo_integrated_stack
from backend.models.song_lookup import IntegratedSongRatingTree, demo_integrated_bst

def test_all_modules():
    print("🧪 Testing All Integrated Modules")
    print("=" * 50)
    
    # Test Stack
    print("\n1. Testing Integrated Stack:")
    stack = demo_integrated_stack()
    
    # Test BST  
    print("\n2. Testing Integrated BST:")
    bst = demo_integrated_bst()
    
    # Test cross-module compatibility
    if stack and bst and stack.data_loader:
        print("\n3. Testing Cross-Module Integration:")
        
        # Get a song from stack
        recent_songs = stack.peek_recent(1)
        if recent_songs:
            song = recent_songs[0]
            print(f"   Song from stack: {song.title}")
            
            # Try to find it in BST
            rating = getattr(song, 'rating', 3.0)
            bst_songs = bst.search_by_rating(rating)
            found_in_bst = any(s.id == song.id for s in bst_songs)
            print(f"   Found in BST: {found_in_bst}")
    
    print("\n✅ Integration testing completed!")

if __name__ == "__main__":
    test_all_modules()