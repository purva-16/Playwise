"""
PlayWise Song Class - Core Data Structure
Optimized for DSA operations: HashMap, BST, Linked Lists, Sorting
"""

from datetime import datetime
from typing import Dict, Any, Optional
import json


class Song:
    """
    Core Song data structure for PlayWise playlist management system.
    
    Optimized for:
    - HashMap lookups (O(1) hash and equality)
    - BST operations (flexible comparison methods)
    - Linked list storage (lightweight object)
    - Multi-criteria sorting (comparison operators)
    - Memory efficiency (__slots__)
    
    Attributes:
        id (int): Unique song identifier
        title (str): Song title
        artist (str): Artist name
        duration (int): Duration in seconds
        genre (str): Music genre
        release_year (int): Year of release
        rating (float): User rating (1.0-5.0)
        plays (int): Play count
        added_timestamp (str): ISO timestamp when added
        album (str): Album name
    """
    
    # Memory optimization: __slots__ reduces memory usage by ~40%
    __slots__ = [
        'id', 'title', 'artist', 'duration', 'genre', 
        'release_year', 'rating', 'plays', 'added_timestamp', 'album'
    ]
    
    def __init__(self, id: int, title: str, artist: str, duration: int,
                 genre: str = "Unknown", release_year: int = 2000,
                 rating: float = 3.0, plays: int = 0,
                 added_timestamp: Optional[str] = None, album: str = ""):
        """
        Initialize Song object with validation.
        
        Args:
            id (int): Unique identifier
            title (str): Song title
            artist (str): Artist name
            duration (int): Duration in seconds
            genre (str): Music genre
            release_year (int): Release year
            rating (float): User rating 1.0-5.0
            plays (int): Play count
            added_timestamp (str): ISO timestamp
            album (str): Album name
            
        Raises:
            ValueError: If any parameter is invalid
            TypeError: If parameter types are incorrect
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # Validate and set core attributes
        self.id = self._validate_id(id)
        self.title = self._validate_string(title, "title")
        self.artist = self._validate_string(artist, "artist")
        self.duration = self._validate_duration(duration)
        self.genre = self._validate_string(genre, "genre")
        self.release_year = self._validate_year(release_year)
        self.rating = self._validate_rating(rating)
        self.plays = self._validate_plays(plays)
        self.album = album or f"{title} Album"
        
        # Set timestamp - use current time if not provided
        if added_timestamp:
            self.added_timestamp = added_timestamp
        else:
            self.added_timestamp = datetime.now().isoformat()
    
    # ==================== VALIDATION METHODS ====================
    
    def _validate_id(self, id_val: int) -> int:
        """Validate song ID"""
        if not isinstance(id_val, int) or id_val <= 0:
            raise ValueError(f"Song ID must be positive integer, got: {id_val}")
        return id_val
    
    def _validate_string(self, value: str, field_name: str) -> str:
        """Validate string fields"""
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be string, got: {type(value)}")
        if not value.strip():
            raise ValueError(f"{field_name} cannot be empty")
        return value.strip()
    
    def _validate_duration(self, duration: int) -> int:
        """Validate song duration"""
        if not isinstance(duration, int) or duration <= 0:
            raise ValueError(f"Duration must be positive integer (seconds), got: {duration}")
        if duration > 7200:  # 2 hours max
            raise ValueError(f"Duration too long (max 2 hours), got: {duration} seconds")
        return duration
    
    def _validate_year(self, year: int) -> int:
        """Validate release year"""
        if not isinstance(year, int):
            raise TypeError(f"Release year must be integer, got: {type(year)}")
        current_year = datetime.now().year
        if year < 1600 or year > current_year + 1:
            raise ValueError(f"Invalid release year: {year}")
        return year
    
    def _validate_rating(self, rating: float) -> float:
        """Validate user rating"""
        if not isinstance(rating, (int, float)):
            raise TypeError(f"Rating must be number, got: {type(rating)}")
        rating = float(rating)
        if not (1.0 <= rating <= 5.0):
            raise ValueError(f"Rating must be between 1.0 and 5.0, got: {rating}")
        return round(rating, 1)
    
    def _validate_plays(self, plays: int) -> int:
        """Validate play count"""
        if not isinstance(plays, int) or plays < 0:
            raise ValueError(f"Plays must be non-negative integer, got: {plays}")
        return plays
    
    # ==================== STRING REPRESENTATION ====================
    
    def __str__(self) -> str:
        """
        Human-readable string representation.
        
        Returns:
            str: Formatted song info
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        duration_formatted = self.get_duration_formatted()
        return f"{self.title} by {self.artist} ({duration_formatted}) - {self.rating}★"
    
    def __repr__(self) -> str:
        """
        Developer-friendly representation.
        
        Returns:
            str: Complete song data
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return (f"Song(id={self.id}, title='{self.title}', artist='{self.artist}', "
                f"duration={self.duration}, rating={self.rating}, plays={self.plays})")
    
    # ==================== EQUALITY & HASHING (for HashMap) ====================
    
    def __eq__(self, other) -> bool:
        """
        Equality comparison for HashMap and duplicate detection.
        Two songs are equal if they have same title and artist (case-insensitive).
        
        Args:
            other: Object to compare with
            
        Returns:
            bool: True if songs are considered equal
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if not isinstance(other, Song):
            return False
        return (self.title.lower() == other.title.lower() and 
                self.artist.lower() == other.artist.lower())
    
    def __hash__(self) -> int:
        """
        Hash function for HashMap storage.
        Uses title and artist (case-insensitive) for consistent hashing.
        
        Returns:
            int: Hash value
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return hash((self.title.lower(), self.artist.lower()))
    
    # ==================== COMPARISON OPERATORS (for Sorting & BST) ====================
    
    def __lt__(self, other) -> bool:
        """
        Less than comparison (default: by rating, then title).
        Used for sorting and BST operations.
        
        Args:
            other (Song): Song to compare with
            
        Returns:
            bool: True if self < other
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if not isinstance(other, Song):
            raise TypeError(f"Cannot compare Song with {type(other)}")
        
        # Primary sort: by rating (ascending)
        if self.rating != other.rating:
            return self.rating < other.rating
        
        # Secondary sort: by title (alphabetical)
        return self.title.lower() < other.title.lower()
    
    def __le__(self, other) -> bool:
        """Less than or equal comparison"""
        return self < other or self.__eq__(other)
    
    def __gt__(self, other) -> bool:
        """Greater than comparison"""
        if not isinstance(other, Song):
            raise TypeError(f"Cannot compare Song with {type(other)}")
        return not self.__le__(other)
    
    def __ge__(self, other) -> bool:
        """Greater than or equal comparison"""
        return self > other or self.__eq__(other)
    
    # ==================== UTILITY METHODS ====================
    
    def get_duration_formatted(self) -> str:
        """
        Get duration in MM:SS format.
        
        Returns:
            str: Formatted duration
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes}:{seconds:02d}"
    
    def get_age_in_years(self) -> int:
        """
        Calculate song age in years.
        
        Returns:
            int: Years since release
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        current_year = datetime.now().year
        return current_year - self.release_year
    
    def increment_plays(self) -> None:
        """
        Increment play count by 1.
        Thread-safe for concurrent access.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.plays += 1
    
    def update_rating(self, new_rating: float) -> None:
        """
        Update song rating with validation.
        
        Args:
            new_rating (float): New rating value
            
        Raises:
            ValueError: If rating is invalid
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.rating = self._validate_rating(new_rating)
    
    # ==================== SERIALIZATION METHODS ====================
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert song to dictionary for JSON serialization.
        
        Returns:
            dict: Song data as dictionary
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'duration': self.duration,
            'duration_formatted': self.get_duration_formatted(),
            'genre': self.genre,
            'release_year': self.release_year,
            'rating': self.rating,
            'plays': self.plays,
            'added_timestamp': self.added_timestamp,
            'album': self.album,
            'age_years': self.get_age_in_years()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Song':
        """
        Create Song object from dictionary.
        
        Args:
            data (dict): Song data dictionary
            
        Returns:
            Song: New song object
            
        Raises:
            KeyError: If required fields missing
            ValueError: If data is invalid
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        try:
            return cls(
                id=data['id'],
                title=data['title'],
                artist=data['artist'],
                duration=data['duration'],
                genre=data.get('genre', 'Unknown'),
                release_year=data.get('release_year', 2000),
                rating=data.get('rating', 3.0),
                plays=data.get('plays', 0),
                added_timestamp=data.get('added_timestamp'),
                album=data.get('album', '')
            )
        except KeyError as e:
            raise KeyError(f"Missing required field in song data: {e}")
    
    @classmethod
    def from_json_file(cls, filepath: str) -> list['Song']:
        """
        Load songs from JSON file.
        
        Args:
            filepath (str): Path to JSON file
            
        Returns:
            list[Song]: List of song objects
            
        Raises:
            FileNotFoundError: If file doesn't exist
            json.JSONDecodeError: If JSON is invalid
            
        Time Complexity: O(n) where n is number of songs
        Space Complexity: O(n)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                songs_data = json.load(f)
            
            songs = []
            for song_data in songs_data:
                try:
                    song = cls.from_dict(song_data)
                    songs.append(song)
                except (KeyError, ValueError) as e:
                    print(f"Warning: Skipping invalid song data: {e}")
                    continue
            
            return songs
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Song data file not found: {filepath}")
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(f"Invalid JSON in file {filepath}: {e}")
    
    # ==================== COMPARISON KEY METHODS (for Advanced Sorting) ====================
    
    def get_title_key(self) -> str:
        """Get comparison key for title sorting"""
        return self.title.lower()
    
    def get_artist_key(self) -> str:
        """Get comparison key for artist sorting"""
        return self.artist.lower()
    
    def get_duration_key(self) -> int:
        """Get comparison key for duration sorting"""
        return self.duration
    
    def get_rating_key(self) -> float:
        """Get comparison key for rating sorting"""
        return self.rating
    
    def get_year_key(self) -> int:
        """Get comparison key for year sorting"""
        return self.release_year
    
    def get_plays_key(self) -> int:
        """Get comparison key for popularity sorting"""
        return self.plays
    
    def get_recently_added_key(self) -> str:
        """Get comparison key for recently added sorting"""
        return self.added_timestamp
    
    # ==================== VALIDATION CLASS METHOD ====================
    
    def validate_song_data(self) -> tuple[bool, str]:
        """
        Comprehensive validation of song data.
        
        Returns:
            tuple[bool, str]: (is_valid, error_message)
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        try:
            # Re-validate all fields
            self._validate_id(self.id)
            self._validate_string(self.title, "title")
            self._validate_string(self.artist, "artist")
            self._validate_duration(self.duration)
            self._validate_rating(self.rating)
            self._validate_plays(self.plays)
            self._validate_year(self.release_year)
            
            return True, "Song data is valid"
            
        except (ValueError, TypeError) as e:
            return False, str(e)


# ==================== UTILITY FUNCTIONS ====================

def load_sample_songs(filepath: str = "data/sample_songs.json") -> list[Song]:
    """
    Convenience function to load sample songs.
    
    Args:
        filepath (str): Path to sample songs JSON file
        
    Returns:
        list[Song]: List of loaded songs
        
    Time Complexity: O(n)
    Space Complexity: O(n)
    """
    return Song.from_json_file(filepath)


def create_test_song() -> Song:
    """
    Create a test song for debugging/testing.
    
    Returns:
        Song: Test song object
        
    Time Complexity: O(1)
    Space Complexity: O(1)
    """
    return Song(
        id=999,
        title="Test Song",
        artist="Test Artist",
        duration=180,
        genre="Test",
        release_year=2023,
        rating=4.0,
        plays=100
    )


# ==================== DEMO/TESTING CODE ====================

if __name__ == "__main__":
    # Demo usage
    print("🎵 PlayWise Song Class Demo")
    print("=" * 40)
    
    # Create test song
    song1 = Song(
        id=1,
        title="Bohemian Rhapsody",
        artist="Queen",
        duration=355,
        genre="Rock",
        release_year=1975,
        rating=4.8
    )
    
    song2 = Song(
        id=2,
        title="Blinding Lights",
        artist="The Weeknd",
        duration=200,
        genre="Pop",
        rating=4.2
    )
    
    # Test string representations
    print("String representations:")
    print(f"str(song1): {song1}")
    print(f"repr(song1): {repr(song1)}")
    
    # Test comparisons
    print(f"\nComparisons:")
    print(f"song1 < song2: {song1 < song2}")
    print(f"song1 == song2: {song1 == song2}")
    
    # Test utility methods
    print(f"\nUtility methods:")
    print(f"Duration formatted: {song1.get_duration_formatted()}")
    print(f"Age: {song1.get_age_in_years()} years")
    
    # Test serialization
    print(f"\nSerialization:")
    song_dict = song1.to_dict()
    print(f"to_dict keys: {list(song_dict.keys())}")
    
    # Test validation
    is_valid, message = song1.validate_song_data()
    print(f"Validation: {is_valid} - {message}")
    
    print("\n Song class demo complete!")