"""
PlayWise Playlist Engine - Integrated Doubly Linked List Implementation
High-performance playlist management with DataLoader integration and O(1) operations where possible
"""

from datetime import datetime
from typing import Optional, List, Iterator, Any, Dict
import threading
import random

# Import unified Song class and DataLoader
from .song import Song
from .data_loader import get_data_loader


class DoublyLinkedNode:
    """
    Node for doubly linked list playlist implementation.
    
    Attributes:
        data (Song): Song object stored in this node
        next (DoublyLinkedNode): Reference to next node
        prev (DoublyLinkedNode): Reference to previous node
    """
    
    __slots__ = ['data', 'next', 'prev']
    
    def __init__(self, data: Song):
        """
        Initialize node with song data.
        
        Args:
            data (Song): Song object to store
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if not isinstance(data, Song):
            raise TypeError(f"Node data must be Song object, got {type(data)}")
        
        self.data = data
        self.next: Optional['DoublyLinkedNode'] = None
        self.prev: Optional['DoublyLinkedNode'] = None
    
    def __str__(self) -> str:
        """String representation for debugging"""
        return f"Node({self.data.title} by {self.data.artist})"
    
    def __repr__(self) -> str:
        """Detailed representation for debugging"""
        return f"DoublyLinkedNode(song_id={self.data.id}, title='{self.data.title}')"


class PlaylistEngine:
    """
    High-performance playlist management using doubly linked list with DataLoader integration.
    
    Features:
    - DataLoader integration for real Song objects
    - O(1) add/remove at ends
    - O(1) lazy playlist reversal
    - O(n) insert/delete at arbitrary positions
    - Thread-safe operations
    - Memory efficient with proper cleanup
    - Iterator support for easy traversal
    - Smart playlist creation from DataLoader
    
    Attributes:
        name (str): Playlist name
        head (DoublyLinkedNode): First node in playlist
        tail (DoublyLinkedNode): Last node in playlist
        size (int): Number of songs in playlist
        created_at (str): Creation timestamp
        is_reversed (bool): Lazy reversal flag
        data_loader: DataLoader instance for song management
    """
    
    def __init__(self, name: str = "My Playlist", data_loader=None):
        """
        Initialize playlist with DataLoader integration.
        
        Args:
            name (str): Playlist name
            data_loader: DataLoader instance (optional, will use singleton if None)
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # Get DataLoader instance
        self.data_loader = data_loader or get_data_loader()
        
        self.name = name
        self.head: Optional[DoublyLinkedNode] = None
        self.tail: Optional[DoublyLinkedNode] = None
        self.size = 0
        self.created_at = datetime.now().isoformat()
        self.is_reversed = False  # For lazy reversal optimization
        self._lock = threading.RLock()  # Thread safety
        
        print(f"🎵 Playlist '{name}' created with DataLoader integration")
        print(f"   Data source: {self.data_loader.json_file_path}")
        print(f"   Songs available: {len(self.data_loader.get_all_songs())}")
    
    # ==================== DATALOADER INTEGRATION METHODS ====================
    
    def add_song_by_id(self, song_id: int) -> bool:
        """
        Add song to playlist by ID from DataLoader
        
        Args:
            song_id: Song ID from the dataset
            
        Returns:
            bool: True if successfully added
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        song = self.data_loader.get_song_by_id(song_id)
        if not song:
            print(f"❌ Song with ID {song_id} not found in dataset")
            return False
        
        return self.add_song(song)
    
    def add_songs_by_ids(self, song_ids: List[int]) -> int:
        """
        Add multiple songs to playlist by their IDs
        
        Args:
            song_ids: List of song IDs from the dataset
            
        Returns:
            int: Number of songs successfully added
            
        Time Complexity: O(n) where n = len(song_ids)
        Space Complexity: O(1)
        """
        added_count = 0
        for song_id in song_ids:
            if self.add_song_by_id(song_id):
                added_count += 1
        
        print(f"✅ Added {added_count}/{len(song_ids)} songs to playlist '{self.name}'")
        return added_count
    
    def add_songs_by_artist(self, artist: str, limit: Optional[int] = None) -> int:
        """
        Add all songs by a specific artist to the playlist
        
        Args:
            artist: Artist name
            limit: Maximum number of songs to add (optional)
            
        Returns:
            int: Number of songs added
            
        Time Complexity: O(n) where n = songs by artist
        Space Complexity: O(1)
        """
        songs = self.data_loader.get_songs_by_artist(artist)
        if limit:
            songs = songs[:limit]
        
        added_count = 0
        for song in songs:
            if self.add_song(song):
                added_count += 1
        
        print(f"✅ Added {added_count} songs by '{artist}' to playlist '{self.name}'")
        return added_count
    
    def add_songs_by_genre(self, genre: str, limit: Optional[int] = None) -> int:
        """
        Add all songs of a specific genre to the playlist
        
        Args:
            genre: Genre name
            limit: Maximum number of songs to add (optional)
            
        Returns:
            int: Number of songs added
            
        Time Complexity: O(n) where n = songs in genre
        Space Complexity: O(1)
        """
        songs = self.data_loader.get_songs_by_genre(genre)
        if limit:
            songs = songs[:limit]
        
        added_count = 0
        for song in songs:
            if self.add_song(song):
                added_count += 1
        
        print(f"✅ Added {added_count} songs from genre '{genre}' to playlist '{self.name}'")
        return added_count
    
    def add_random_songs(self, count: int) -> int:
        """
        Add random songs from DataLoader to the playlist
        
        Args:
            count: Number of random songs to add
            
        Returns:
            int: Number of songs actually added
            
        Time Complexity: O(n) where n = count
        Space Complexity: O(1)
        """
        all_songs = self.data_loader.get_all_songs()
        if not all_songs:
            print("❌ No songs available in dataset")
            return 0
        
        # Select random songs without replacement
        selected_songs = random.sample(all_songs, min(count, len(all_songs)))
        
        added_count = 0
        for song in selected_songs:
            if self.add_song(song):
                added_count += 1
        
        print(f"✅ Added {added_count} random songs to playlist '{self.name}'")
        return added_count
    
    def create_smart_playlist(self, criteria: Dict[str, Any], limit: int = 50) -> int:
        """
        Create smart playlist based on criteria from DataLoader
        
        Args:
            criteria: Dictionary with filtering criteria
                     - min_rating: Minimum rating
                     - max_duration: Maximum duration in seconds
                     - genres: List of genres to include
                     - artists: List of artists to include
                     - min_plays: Minimum play count
            limit: Maximum number of songs to add
            
        Returns:
            int: Number of songs added
            
        Time Complexity: O(n) where n = total songs in dataset
        Space Complexity: O(k) where k = matching songs
        """
        all_songs = self.data_loader.get_all_songs()
        matching_songs = []
        
        for song in all_songs:
            # Check rating criteria
            if 'min_rating' in criteria and song.rating < criteria['min_rating']:
                continue
            
            # Check duration criteria
            if 'max_duration' in criteria and song.duration > criteria['max_duration']:
                continue
            
            # Check genre criteria
            if 'genres' in criteria and song.genre not in criteria['genres']:
                continue
            
            # Check artist criteria
            if 'artists' in criteria and song.artist not in criteria['artists']:
                continue
            
            # Check plays criteria
            if 'min_plays' in criteria and song.plays < criteria['min_plays']:
                continue
            
            matching_songs.append(song)
        
        # Sort by rating (highest first) and limit
        matching_songs.sort(key=lambda s: s.rating, reverse=True)
        selected_songs = matching_songs[:limit]
        
        added_count = 0
        for song in selected_songs:
            if self.add_song(song):
                added_count += 1
        
        print(f"✅ Created smart playlist with {added_count} songs matching criteria")
        return added_count
    
    # ==================== CORE PLAYLIST OPERATIONS ====================
    
    def add_song(self, song: Song) -> bool:
        """
        Add song to the end of playlist.
        
        Args:
            song (Song): Song to add
            
        Returns:
            bool: True if successfully added
            
        Raises:
            TypeError: If song is not Song object
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        with self._lock:
            if not isinstance(song, Song):
                raise TypeError(f"Expected Song object, got {type(song)}")
            
            new_node = DoublyLinkedNode(song)
            
            if self.is_empty():
                # First song in playlist
                self.head = new_node
                self.tail = new_node
            else:
                # Add to end
                if self.is_reversed:
                    # When reversed, "end" is actually the head
                    new_node.next = self.head
                    self.head.prev = new_node
                    self.head = new_node
                else:
                    # Normal case: add to tail
                    new_node.prev = self.tail
                    self.tail.next = new_node
                    self.tail = new_node
            
            self.size += 1
            return True
    
    def insert_song(self, index: int, song: Song) -> bool:
        """
        Insert song at specific index.
        
        Args:
            index (int): Position to insert (0-based)
            song (Song): Song to insert
            
        Returns:
            bool: True if successfully inserted
            
        Raises:
            IndexError: If index is out of range
            TypeError: If song is not Song object
            
        Time Complexity: O(n) - need to traverse to index
        Space Complexity: O(1)
        """
        with self._lock:
            if not isinstance(song, Song):
                raise TypeError(f"Expected Song object, got {type(song)}")
            
            # Handle edge cases
            if index < 0 or index > self.size:
                raise IndexError(f"Index {index} out of range for playlist of size {self.size}")
            
            # Special cases for efficiency
            if index == 0:
                return self._insert_at_beginning(song)
            elif index == self.size:
                return self.add_song(song)
            
            # Insert in middle
            return self._insert_at_middle(index, song)
    
    def insert_song_by_id(self, index: int, song_id: int) -> bool:
        """
        Insert song from DataLoader at specific index
        
        Args:
            index: Position to insert
            song_id: Song ID from dataset
            
        Returns:
            bool: True if successfully inserted
        """
        song = self.data_loader.get_song_by_id(song_id)
        if not song:
            print(f"❌ Song with ID {song_id} not found in dataset")
            return False
        
        return self.insert_song(index, song)
    
    def _insert_at_beginning(self, song: Song) -> bool:
        """Insert song at the beginning of playlist - O(1)"""
        new_node = DoublyLinkedNode(song)
        
        if self.is_empty():
            self.head = new_node
            self.tail = new_node
        else:
            if self.is_reversed:
                # When reversed, beginning is actually the tail
                new_node.prev = self.tail
                self.tail.next = new_node
                self.tail = new_node
            else:
                # Normal case: add to head
                new_node.next = self.head
                self.head.prev = new_node
                self.head = new_node
        
        self.size += 1
        return True
    
    def _insert_at_middle(self, index: int, song: Song) -> bool:
        """Insert song at middle position - O(n)"""
        new_node = DoublyLinkedNode(song)
        current = self._get_node_at_index(index)
        
        # Insert before current node
        new_node.next = current
        new_node.prev = current.prev
        
        if current.prev:
            current.prev.next = new_node
        else:
            # Inserting at head
            self.head = new_node
        
        current.prev = new_node
        self.size += 1
        return True
    
    def delete_song(self, index: int) -> Optional[Song]:
        """
        Delete song at specific index.
        
        Args:
            index (int): Index of song to delete (supports negative indexing)
            
        Returns:
            Song: Deleted song object, None if not found
            
        Raises:
            IndexError: If index is out of range
            
        Time Complexity: O(n) - need to traverse to index
        Space Complexity: O(1)
        """
        with self._lock:
            if self.is_empty():
                raise IndexError("Cannot delete from empty playlist")
            
            # Handle negative indexing
            if index < 0:
                index = self.size + index
            
            if index < 0 or index >= self.size:
                raise IndexError(f"Index {index} out of range for playlist of size {self.size}")
            
            # Special cases for efficiency
            if self.size == 1:
                return self._delete_single_song()
            elif index == 0:
                return self._delete_first_song()
            elif index == self.size - 1:
                return self._delete_last_song()
            
            # Delete from middle
            return self._delete_middle_song(index)
    
    def delete_song_by_id(self, song_id: int) -> bool:
        """
        Delete song by ID from playlist
        
        Args:
            song_id: Song ID to remove
            
        Returns:
            bool: True if song was found and removed
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        index = self.find_song_by_id(song_id)
        if index is not None:
            self.delete_song(index)
            print(f"✅ Removed song with ID {song_id} from playlist")
            return True
        
        print(f"❌ Song with ID {song_id} not found in playlist")
        return False
    
    def _delete_single_song(self) -> Song:
        """Delete the only song in playlist - O(1)"""
        song = self.head.data
        self.head = None
        self.tail = None
        self.size = 0
        return song
    
    def _delete_first_song(self) -> Song:
        """Delete first song - O(1)"""
        if self.is_reversed:
            # When reversed, first is actually tail
            song = self.tail.data
            self.tail = self.tail.prev
            if self.tail:
                self.tail.next = None
            else:
                self.head = None
        else:
            # Normal case: delete head
            song = self.head.data
            self.head = self.head.next
            if self.head:
                self.head.prev = None
            else:
                self.tail = None
        
        self.size -= 1
        return song
    
    def _delete_last_song(self) -> Song:
        """Delete last song - O(1)"""
        if self.is_reversed:
            # When reversed, last is actually head
            song = self.head.data
            self.head = self.head.next
            if self.head:
                self.head.prev = None
            else:
                self.tail = None
        else:
            # Normal case: delete tail
            song = self.tail.data
            self.tail = self.tail.prev
            if self.tail:
                self.tail.next = None
            else:
                self.head = None
        
        self.size -= 1
        return song
    
    def _delete_middle_song(self, index: int) -> Song:
        """Delete song from middle - O(n)"""
        node = self._get_node_at_index(index)
        song = node.data
        
        # Update pointers
        if node.prev:
            node.prev.next = node.next
        if node.next:
            node.next.prev = node.prev
        
        # Clean up references
        node.prev = None
        node.next = None
        
        self.size -= 1
        return song
    
    def move_song(self, from_index: int, to_index: int) -> bool:
        """
        Move song from one position to another.
        
        Args:
            from_index (int): Current position of song (supports negative indexing)
            to_index (int): Target position (supports negative indexing)
            
        Returns:
            bool: True if successfully moved
            
        Raises:
            IndexError: If indices are out of range
            
        Time Complexity: O(n) - traverse + delete + insert
        Space Complexity: O(1)
        """
        with self._lock:
            # Handle negative indexing
            if from_index < 0:
                from_index = self.size + from_index
            if to_index < 0:
                to_index = self.size + to_index
                
            if from_index == to_index:
                return True  # No-op
            
            if (from_index < 0 or from_index >= self.size or 
                to_index < 0 or to_index >= self.size):
                raise IndexError("Move indices out of range")
            
            # Extract song
            song = self.delete_song(from_index)
            
            # Adjust target index if necessary
            if to_index > from_index:
                to_index -= 1  # Account for deletion shifting indices
            
            # Insert at new position
            self.insert_song(to_index, song)
            return True
    
    def reverse_playlist(self) -> None:
        """
        Reverse the entire playlist using lazy evaluation.
        Instead of actually reversing nodes, just flip a flag.
        
        Time Complexity: O(1) - lazy reversal
        Space Complexity: O(1)
        """
        with self._lock:
            self.is_reversed = not self.is_reversed
            print(f"🔄 Playlist '{self.name}' {'reversed' if self.is_reversed else 'restored to normal order'}")
    
    def shuffle_playlist(self) -> None:
        """
        Randomly shuffle the entire playlist
        
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        if self.size <= 1:
            return
        
        with self._lock:
            # Convert to list, shuffle, rebuild
            songs = self.to_list()
            random.shuffle(songs)
            
            # Clear and rebuild
            self.clear()
            for song in songs:
                self.add_song(song)
            
            print(f"🔀 Playlist '{self.name}' shuffled")
    
    def swap_songs(self, index1: int, index2: int) -> bool:
        """
        Swap two songs in the playlist.
        
        Args:
            index1 (int): First song index (supports negative indexing)
            index2 (int): Second song index (supports negative indexing)
            
        Returns:
            bool: True if successfully swapped
            
        Time Complexity: O(n) - need to find both nodes
        Space Complexity: O(1)
        """
        with self._lock:
            # Handle negative indexing
            if index1 < 0:
                index1 = self.size + index1
            if index2 < 0:
                index2 = self.size + index2
                
            if index1 == index2:
                return True
            
            if (index1 < 0 or index1 >= self.size or 
                index2 < 0 or index2 >= self.size):
                raise IndexError("Swap indices out of range")
            
            node1 = self._get_node_at_index(index1)
            node2 = self._get_node_at_index(index2)
            
            # Swap the song data (simpler than swapping nodes)
            node1.data, node2.data = node2.data, node1.data
            return True
    
    # ==================== SEARCH & ACCESS OPERATIONS ====================
    
    def get_song(self, index: int) -> Song:
        """
        Get song at specific index.
        
        Args:
            index (int): Song index (supports negative indexing)
            
        Returns:
            Song: Song at index
            
        Raises:
            IndexError: If index out of range
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        # Handle negative indexing
        if index < 0:
            index = self.size + index
            
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} out of range for playlist of size {self.size}")
        
        node = self._get_node_at_index(index)
        return node.data
    
    def find_song_by_id(self, song_id: int) -> Optional[int]:
        """
        Find index of song by ID.
        
        Args:
            song_id (int): Song ID to search for
            
        Returns:
            int: Index of song, None if not found
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        for index, song in enumerate(self):
            if song.id == song_id:
                return index
        return None
    
    def find_song_by_title(self, title: str) -> Optional[int]:
        """
        Find index of song by title (case-insensitive).
        
        Args:
            title (str): Song title to search for
            
        Returns:
            int: Index of song, None if not found
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        title_lower = title.lower()
        for index, song in enumerate(self):
            if song.title.lower() == title_lower:
                return index
        return None
    
    def find_songs_by_artist(self, artist: str) -> List[int]:
        """
        Find all indices of songs by specific artist
        
        Args:
            artist: Artist name to search for
            
        Returns:
            List[int]: List of indices where songs by artist are found
            
        Time Complexity: O(n)
        Space Complexity: O(k) where k = number of matches
        """
        artist_lower = artist.lower()
        indices = []
        for index, song in enumerate(self):
            if song.artist.lower() == artist_lower:
                indices.append(index)
        return indices
    
    def find_songs_by_genre(self, genre: str) -> List[int]:
        """
        Find all indices of songs by specific genre
        
        Args:
            genre: Genre name to search for
            
        Returns:
            List[int]: List of indices where songs of genre are found
            
        Time Complexity: O(n)
        Space Complexity: O(k) where k = number of matches
        """
        genre_lower = genre.lower()
        indices = []
        for index, song in enumerate(self):
            if song.genre.lower() == genre_lower:
                indices.append(index)
        return indices
    
    def _get_node_at_index(self, index: int) -> DoublyLinkedNode:
        """
        Internal method to get node at specific index.
        Optimized to traverse from head or tail based on index.
        
        Args:
            index (int): Index to find (must be positive, already converted)
            
        Returns:
            DoublyLinkedNode: Node at index
            
        Time Complexity: O(n/2) average case
        Space Complexity: O(1)
        """
        if index < 0 or index >= self.size:
            raise IndexError(f"Index {index} out of range")
        
        # Optimization: traverse from closer end
        if index < self.size // 2:
            # Traverse from head
            current = self.head if not self.is_reversed else self.tail
            direction = 'next' if not self.is_reversed else 'prev'
            
            for _ in range(index):
                current = getattr(current, direction)
        else:
            # Traverse from tail
            current = self.tail if not self.is_reversed else self.head
            direction = 'prev' if not self.is_reversed else 'next'
            
            for _ in range(self.size - 1 - index):
                current = getattr(current, direction)
        
        return current
    
    # ==================== UTILITY OPERATIONS ====================
    
    def is_empty(self) -> bool:
        """
        Check if playlist is empty.
        
        Returns:
            bool: True if empty
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return self.size == 0
    
    def get_length(self) -> int:
        """
        Get playlist length.
        
        Returns:
            int: Number of songs
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return self.size
    
    def clear(self) -> None:
        """
        Remove all songs from playlist.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        with self._lock:
            self.head = None
            self.tail = None
            self.size = 0
            self.is_reversed = False
            print(f"🗑️  Cleared playlist '{self.name}'")
    
    def get_total_duration(self) -> int:
        """
        Calculate total playlist duration in seconds.
        
        Returns:
            int: Total duration in seconds
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        return sum(song.duration for song in self)
    
    def get_total_duration_formatted(self) -> str:
        """
        Get total duration in HH:MM:SS format.
        
        Returns:
            str: Formatted duration
            
        Time Complexity: O(n)
        Space Complexity: O(1)
        """
        total_seconds = self.get_total_duration()
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"
    
    def get_playlist_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive playlist statistics
        
        Returns:
            Dict: Playlist statistics including genre/artist breakdowns
            
        Time Complexity: O(n)
        Space Complexity: O(k) where k = unique artists/genres
        """
        if self.is_empty():
            return {
                "total_songs": 0,
                "total_duration": "0:00",
                "average_rating": 0.0,
                "unique_artists": 0,
                "unique_genres": 0,
                "artist_breakdown": {},
                "genre_breakdown": {},
                "rating_distribution": {}
            }
        
        artists = {}
        genres = {}
        ratings = []
        
        for song in self:
            # Artist breakdown
            artists[song.artist] = artists.get(song.artist, 0) + 1
            
            # Genre breakdown
            genres[song.genre] = genres.get(song.genre, 0) + 1
            
            # Collect ratings
            ratings.append(song.rating)
        
        # Rating distribution
        rating_dist = {"1-2": 0, "2-3": 0, "3-4": 0, "4-5": 0}
        for rating in ratings:
            if 1.0 <= rating < 2.0:
                rating_dist["1-2"] += 1
            elif 2.0 <= rating < 3.0:
                rating_dist["2-3"] += 1
            elif 3.0 <= rating < 4.0:
                rating_dist["3-4"] += 1
            elif 4.0 <= rating <= 5.0:
                rating_dist["4-5"] += 1
        
        return {
            "total_songs": self.size,
            "total_duration": self.get_total_duration_formatted(),
            "average_rating": sum(ratings) / len(ratings),
            "unique_artists": len(artists),
            "unique_genres": len(genres),
            "artist_breakdown": dict(sorted(artists.items(), key=lambda x: x[1], reverse=True)[:10]),
            "genre_breakdown": dict(sorted(genres.items(), key=lambda x: x[1], reverse=True)),
            "rating_distribution": rating_dist
        }
    
    def get_songs_slice(self, start: int, end: int) -> List[Song]:
        """
        Get a slice of songs from the playlist.
        
        Args:
            start (int): Start index (inclusive)
            end (int): End index (exclusive)
            
        Returns:
            List[Song]: Songs in the specified range
            
        Time Complexity: O(n)
        Space Complexity: O(k) where k = end - start
        """
        if start < 0 or end > self.size or start >= end:
            raise ValueError("Invalid slice range")
        
        songs = []
        for i in range(start, end):
            songs.append(self.get_song(i))
        return songs
    
    # ==================== CONVERSION METHODS ====================
    
    def to_list(self) -> List[Song]:
        """
        Convert playlist to Python list.
        
        Returns:
            List[Song]: List of songs in order
            
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        return [song for song in self]
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert playlist to dictionary for serialization with DataLoader info.
        
        Returns:
            dict: Playlist data with metadata and DataLoader integration info
            
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        stats = self.get_playlist_stats()
        
        return {
            'name': self.name,
            'size': self.size,
            'created_at': self.created_at,
            'total_duration': self.get_total_duration(),
            'total_duration_formatted': self.get_total_duration_formatted(),
            'is_reversed': self.is_reversed,
            'data_loader_info': {
                'data_source': self.data_loader.json_file_path,
                'total_songs_available': len(self.data_loader.get_all_songs()),
                'is_loaded': self.data_loader.is_loaded()
            },
            'playlist_stats': stats,
            'songs': [song.to_dict() if hasattr(song, 'to_dict') else {
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'duration': song.duration,
                'genre': song.genre,
                'rating': song.rating
            } for song in self]
        }
    
    @classmethod
    def from_songs(cls, songs: List[Song], name: str = "Imported Playlist", data_loader=None) -> 'PlaylistEngine':
        """
        Create playlist from list of songs with DataLoader integration.
        
        Args:
            songs (List[Song]): Songs to add
            name (str): Playlist name
            data_loader: DataLoader instance (optional)
            
        Returns:
            PlaylistEngine: New playlist with songs
            
        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        playlist = cls(name, data_loader)
        for song in songs:
            playlist.add_song(song)
        return playlist
    
    @classmethod
    def from_dataloader_criteria(cls, criteria: Dict[str, Any], name: str = "Smart Playlist", 
                                data_loader=None, limit: int = 50) -> 'PlaylistEngine':
        """
        Create playlist from DataLoader using specific criteria
        
        Args:
            criteria: Filtering criteria (same as create_smart_playlist)
            name: Playlist name
            data_loader: DataLoader instance (optional)
            limit: Maximum songs to include
            
        Returns:
            PlaylistEngine: New playlist matching criteria
        """
        playlist = cls(name, data_loader)
        playlist.create_smart_playlist(criteria, limit)
        return playlist
    
    @classmethod
    def create_top_rated_playlist(cls, limit: int = 25, min_rating: float = 4.0, 
                                 data_loader=None) -> 'PlaylistEngine':
        """
        Create playlist with top-rated songs from DataLoader
        
        Args:
            limit: Maximum number of songs
            min_rating: Minimum rating threshold
            data_loader: DataLoader instance (optional)
            
        Returns:
            PlaylistEngine: Playlist with top-rated songs
        """
        criteria = {'min_rating': min_rating}
        return cls.from_dataloader_criteria(criteria, f"Top Rated (≥{min_rating}★)", data_loader, limit)
    
    @classmethod
    def create_genre_playlist(cls, genre: str, limit: int = 30, data_loader=None) -> 'PlaylistEngine':
        """
        Create playlist with songs from specific genre
        
        Args:
            genre: Genre to filter by
            limit: Maximum number of songs
            data_loader: DataLoader instance (optional)
            
        Returns:
            PlaylistEngine: Genre-specific playlist
        """
        criteria = {'genres': [genre]}
        return cls.from_dataloader_criteria(criteria, f"{genre} Playlist", data_loader, limit)
    
    @classmethod
    def create_artist_playlist(cls, artist: str, data_loader=None) -> 'PlaylistEngine':
        """
        Create playlist with all songs from specific artist
        
        Args:
            artist: Artist name
            data_loader: DataLoader instance (optional)
            
        Returns:
            PlaylistEngine: Artist-specific playlist
        """
        playlist = cls(f"{artist} - Complete", data_loader)
        playlist.add_songs_by_artist(artist)
        return playlist
    
    # ==================== ITERATOR SUPPORT ====================
    
    def __iter__(self) -> Iterator[Song]:
        """
        Make playlist iterable.
        
        Returns:
            Iterator[Song]: Song iterator
            
        Time Complexity: O(1) per iteration
        Space Complexity: O(1)
        """
        current = self.head if not self.is_reversed else self.tail
        direction = 'next' if not self.is_reversed else 'prev'
        
        while current is not None:
            yield current.data
            current = getattr(current, direction)
    
    def __len__(self) -> int:
        """Support len() function"""
        return self.size
    
    def __getitem__(self, index: int) -> Song:
        """Support playlist[index] syntax with negative indexing"""
        if index < 0:
            index = self.size + index  # Convert negative index to positive
        return self.get_song(index)
    
    def __bool__(self) -> bool:
        """Support boolean evaluation"""
        return not self.is_empty()
    
    # ==================== STRING REPRESENTATION ====================
    
    def __str__(self) -> str:
        """
        Human-readable string representation.
        
        Returns:
            str: Playlist summary
        """
        if self.is_empty():
            return f"Empty playlist '{self.name}'"
        
        duration = self.get_total_duration_formatted()
        return f"Playlist '{self.name}' - {self.size} songs ({duration})"
    
    def __repr__(self) -> str:
        """Developer-friendly representation"""
        return (f"PlaylistEngine(name='{self.name}', size={self.size}, "
                f"reversed={self.is_reversed}, data_source='{self.data_loader.json_file_path}')")
    
    # ==================== DEBUG & VISUALIZATION ====================
    
    def print_playlist(self, limit: int = None) -> None:
        """
        Print playlist contents with DataLoader info
        
        Args:
            limit: Maximum number of songs to display (None for all)
        """
        print(f"\n🎵 {self}")
        print("=" * 70)
        
        if self.is_empty():
            print("(Empty playlist)")
            print(f"📊 Data source: {self.data_loader.json_file_path}")
            print(f"📊 Songs available: {len(self.data_loader.get_all_songs())}")
            return
        
        # Display songs
        songs_to_show = list(self)
        if limit and len(songs_to_show) > limit:
            songs_to_show = songs_to_show[:limit]
            show_truncated = True
        else:
            show_truncated = False
        
        for i, song in enumerate(songs_to_show):
            duration_str = f"{song.duration // 60}:{song.duration % 60:02d}"
            print(f"{i+1:2d}. {song.title} by {song.artist}")
            print(f"     Genre: {song.genre} | Duration: {duration_str} | Rating: {song.rating}★")
        
        if show_truncated:
            print(f"     ... and {self.size - limit} more songs")
        
        print(f"\n📊 Playlist Stats:")
        stats = self.get_playlist_stats()
        print(f"   Total: {self.get_total_duration_formatted()}")
        print(f"   Average Rating: {stats['average_rating']:.1f}★")
        print(f"   Unique Artists: {stats['unique_artists']}")
        print(f"   Unique Genres: {stats['unique_genres']}")
        
        if self.is_reversed:
            print("⚠️  Playlist is in reversed order")
        
        print(f"\n📁 Data Source: {self.data_loader.json_file_path}")
        print(f"📁 Songs Available: {len(self.data_loader.get_all_songs())}")
    
    def get_debug_info(self) -> Dict[str, Any]:
        """Get debug information about playlist structure with DataLoader info"""
        return {
            'name': self.name,
            'size': self.size,
            'is_empty': self.is_empty(),
            'is_reversed': self.is_reversed,
            'head_song': self.head.data.title if self.head else None,
            'tail_song': self.tail.data.title if self.tail else None,
            'total_duration': self.get_total_duration_formatted(),
            'memory_nodes': self.size,  # Each song = 1 node
            'created_at': self.created_at,
            'data_loader_integration': {
                'data_source': self.data_loader.json_file_path,
                'songs_available': len(self.data_loader.get_all_songs()),
                'is_loaded': self.data_loader.is_loaded(),
                'cache_info': self.data_loader.get_cache_info()
            }
        }


# ==================== INTEGRATION UTILITY FUNCTIONS ====================

def create_playlist_from_ids(song_ids: List[int], name: str = "Custom Playlist", 
                           data_loader=None) -> PlaylistEngine:
    """
    Factory function to create playlist from song IDs
    
    Args:
        song_ids: List of song IDs from DataLoader
        name: Playlist name
        data_loader: DataLoader instance (optional)
        
    Returns:
        PlaylistEngine: Playlist with specified songs
    """
    playlist = PlaylistEngine(name, data_loader)
    playlist.add_songs_by_ids(song_ids)
    return playlist


def create_random_playlist(size: int = 20, name: str = "Random Mix", 
                         data_loader=None) -> PlaylistEngine:
    """
    Factory function to create random playlist
    
    Args:
        size: Number of random songs
        name: Playlist name
        data_loader: DataLoader instance (optional)
        
    Returns:
        PlaylistEngine: Random playlist
    """
    playlist = PlaylistEngine(name, data_loader)
    playlist.add_random_songs(size)
    return playlist


def demo_integrated_playlist_engine():
    """
    Demo function showing DataLoader integration
    """
    print("=== PlayWise Integrated Playlist Engine Demo ===\n")
    
    try:
        # Initialize playlist engine with DataLoader
        print("🎵 Creating playlists with DataLoader integration...\n")
        
        # 1. Create empty playlist and add songs manually
        my_playlist = PlaylistEngine("My Custom Playlist")
        
        # Add some random songs
        my_playlist.add_random_songs(5)
        
        print("1. Custom Playlist with Random Songs:")
        my_playlist.print_playlist()
        
        # 2. Create genre-based playlist
        print("\n" + "="*70 + "\n")
        print("2. Creating Classical Music Playlist:")
        
        # Get available genres
        all_songs = my_playlist.data_loader.get_all_songs()
        if all_songs:
            available_genres = list(my_playlist.data_loader.get_unique_genres())
            print(f"   Available genres: {', '.join(list(available_genres)[:5])}...")
            
            # Try to create genre playlist
            if available_genres:
                first_genre = list(available_genres)[0]
                genre_playlist = PlaylistEngine.create_genre_playlist(first_genre, limit=10)
                genre_playlist.print_playlist(limit=5)
        
        # 3. Create top-rated playlist
        print("\n" + "="*70 + "\n")
        print("3. Top Rated Songs Playlist:")
        top_rated = PlaylistEngine.create_top_rated_playlist(limit=8, min_rating=3.5)
        top_rated.print_playlist()
        
        # 4. Demo playlist operations
        print("\n" + "="*70 + "\n")
        print("4. Playlist Operations Demo:")
        
        # Shuffle
        print("   Original order:")
        for i, song in enumerate(list(my_playlist)[:3]):
            print(f"      {i+1}. {song.title}")
        
        my_playlist.shuffle_playlist()
        print("   After shuffle:")
        for i, song in enumerate(list(my_playlist)[:3]):
            print(f"      {i+1}. {song.title}")
        
        # Reverse
        my_playlist.reverse_playlist()
        print("   After reverse:")
        for i, song in enumerate(list(my_playlist)[:3]):
            print(f"      {i+1}. {song.title}")
        
        # 5. Smart playlist with criteria
        print("\n" + "="*70 + "\n")
        print("5. Smart Playlist Creation:")
        
        criteria = {
            'min_rating': 3.0,
            'max_duration': 300  # 5 minutes or less
        }
        
        smart_playlist = PlaylistEngine("Short & Sweet")
        added = smart_playlist.create_smart_playlist(criteria, limit=10)
        
        if added > 0:
            print(f"   Created smart playlist with {added} songs")
            smart_playlist.print_playlist(limit=5)
        else:
            print("   No songs matched the criteria")
        
        # 6. Performance summary
        print("\n" + "="*70 + "\n")
        print("6. Integration Summary:")
        debug_info = my_playlist.get_debug_info()
        print(f"   Playlists created: 4")
        print(f"   Data source: {debug_info['data_loader_integration']['data_source']}")
        print(f"   Songs available: {debug_info['data_loader_integration']['songs_available']}")
        print(f"   Memory efficiency: {debug_info['memory_nodes']} nodes for {debug_info['size']} songs")
        
        return {
            'my_playlist': my_playlist,
            'genre_playlist': genre_playlist if 'genre_playlist' in locals() else None,
            'top_rated': top_rated,
            'smart_playlist': smart_playlist
        }
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("   Make sure your JSON file is available and properly formatted")
        return None


# ==================== DEMO/TESTING CODE ====================

if __name__ == "__main__":
    demo_integrated_playlist_engine()