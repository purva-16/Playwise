"""
DataLoader Service - Centralized JSON Data Management
Loads 100-song dataset and provides Song objects to all modules
Author: PlayWise Development Team
Date: 2025

Features:
- JSON file loading with error handling
- Song object validation and creation
- Caching for performance optimization
- Single source of truth for all modules
- Memory-efficient data management
"""

import json
import os
import time
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from datetime import datetime


# Import Song class - adjust path as needed for your project structure
from .song import Song  # Uncomment when integrating with actual project



@dataclass
class DataLoadStats:
    """Statistics about data loading operation"""
    total_songs: int
    load_time: float
    file_size_mb: float
    validation_errors: int
    unique_artists: int
    unique_genres: int
    avg_rating: float
    total_duration_minutes: float
    data_source: str
    loaded_timestamp: str


class DataLoaderError(Exception):
    """Custom exception for DataLoader operations"""
    pass


class DataLoader:
    """
    Centralized data loading service for PlayWise system
    Handles JSON loading, Song object creation, and caching
    """
    
    def __init__(self, json_file_path: str = "data/sample_songs.json"):
        """
        Initialize DataLoader
        
        Args:
            json_file_path: Path to JSON file containing song data
        """
        self.json_file_path = json_file_path
        self._songs: List[Song] = []
        self._songs_by_id: Dict[int, Song] = {}
        self._songs_by_artist: Dict[str, List[Song]] = {}
        self._songs_by_genre: Dict[str, List[Song]] = {}
        self._is_loaded = False
        self._load_stats: Optional[DataLoadStats] = None
        self._cache_timestamp: Optional[str] = None
        
    def load_data(self, force_reload: bool = False) -> DataLoadStats:
        """
        Load song data from JSON file
        
        Args:
            force_reload: Force reload even if data is already loaded
            
        Returns:
            DataLoadStats with loading information
            
        Raises:
            DataLoaderError: If loading fails
        """
        if self._is_loaded and not force_reload:
            return self._load_stats
        
        start_time = time.time()
        
        try:
            # Check if file exists
            if not os.path.exists(self.json_file_path):
                raise DataLoaderError(f"JSON file not found: {self.json_file_path}")
            
            # Get file size
            file_size_bytes = os.path.getsize(self.json_file_path)
            file_size_mb = file_size_bytes / (1024 * 1024)
            
            # Load JSON data
            with open(self.json_file_path, 'r', encoding='utf-8') as file:
                json_data = json.load(file)
            
            # Validate JSON structure
            if not isinstance(json_data, list):
                raise DataLoaderError("JSON file must contain an array of song objects")
            
            # Clear existing data
            self._clear_cache()
            
            # Process each song
            validation_errors = 0
            for song_data in json_data:
                try:
                    song = self._create_song_from_json(song_data)
                    self._add_song_to_cache(song)
                except (ValueError, TypeError, KeyError) as e:
                    validation_errors += 1
                    print(f"⚠️  Validation error for song {song_data.get('id', 'unknown')}: {e}")
                    continue
            
            load_time = time.time() - start_time
            
            # Calculate statistics
            stats = self._calculate_stats(load_time, file_size_mb, validation_errors)
            
            self._load_stats = stats
            self._is_loaded = True
            self._cache_timestamp = datetime.now().isoformat()
            
            print(f"✅ Successfully loaded {stats.total_songs} songs in {stats.load_time:.3f}s")
            return stats
            
        except json.JSONDecodeError as e:
            raise DataLoaderError(f"Invalid JSON format: {e}")
        except FileNotFoundError:
            raise DataLoaderError(f"File not found: {self.json_file_path}")
        except Exception as e:
            raise DataLoaderError(f"Unexpected error loading data: {e}")
    
    def _create_song_from_json(self, song_data: Dict) -> Song:
        """
        Create Song object from JSON data
        
        Args:
            song_data: Dictionary with song information
            
        Returns:
            Song object
            
        Raises:
            ValueError, TypeError, KeyError: If validation fails
        """
        # Extract required fields
        required_fields = ['id', 'title', 'artist', 'duration']
        for field in required_fields:
            if field not in song_data:
                raise KeyError(f"Missing required field: {field}")
        
        # Create Song object with validation
        song = Song(
            id=song_data['id'],
            title=song_data['title'],
            artist=song_data['artist'],
            duration=song_data['duration'],
            genre=song_data.get('genre', 'Unknown'),
            release_year=song_data.get('release_year', 2000),
            rating=song_data.get('rating', 3.0),
            plays=song_data.get('plays', 0),
            added_timestamp=song_data.get('added_timestamp'),
            album=song_data.get('album', '')
        )
        
        return song
    
    def _add_song_to_cache(self, song: Song) -> None:
        """Add song to internal caches"""
        # Main list
        self._songs.append(song)
        
        # ID index
        self._songs_by_id[song.id] = song
        
        # Artist index
        if song.artist not in self._songs_by_artist:
            self._songs_by_artist[song.artist] = []
        self._songs_by_artist[song.artist].append(song)
        
        # Genre index
        if song.genre not in self._songs_by_genre:
            self._songs_by_genre[song.genre] = []
        self._songs_by_genre[song.genre].append(song)
    
    def _clear_cache(self) -> None:
        """Clear all cached data"""
        self._songs.clear()
        self._songs_by_id.clear()
        self._songs_by_artist.clear()
        self._songs_by_genre.clear()
    
    def _calculate_stats(self, load_time: float, file_size_mb: float, validation_errors: int) -> DataLoadStats:
        """Calculate loading statistics"""
        total_duration = sum(song.duration for song in self._songs)
        avg_rating = sum(song.rating for song in self._songs) / len(self._songs) if self._songs else 0
        
        return DataLoadStats(
            total_songs=len(self._songs),
            load_time=round(load_time, 6),
            file_size_mb=round(file_size_mb, 4),
            validation_errors=validation_errors,
            unique_artists=len(self._songs_by_artist),
            unique_genres=len(self._songs_by_genre),
            avg_rating=round(avg_rating, 2),
            total_duration_minutes=round(total_duration / 60, 1),
            data_source=self.json_file_path,
            loaded_timestamp=datetime.now().isoformat()
        )
    
    # ==================== PUBLIC DATA ACCESS METHODS ====================
    
    def get_all_songs(self, ensure_loaded: bool = True) -> List[Song]:
        """
        Get all songs as list
        
        Args:
            ensure_loaded: Automatically load data if not loaded
            
        Returns:
            List of all Song objects
        """
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return self._songs.copy()  # Return copy to prevent external modification
    
    def get_song_by_id(self, song_id: int, ensure_loaded: bool = True) -> Optional[Song]:
        """
        Get song by ID
        
        Args:
            song_id: Song ID to find
            ensure_loaded: Automatically load data if not loaded
            
        Returns:
            Song object or None if not found
        """
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return self._songs_by_id.get(song_id)
    
    def get_songs_by_artist(self, artist: str, ensure_loaded: bool = True) -> List[Song]:
        """
        Get all songs by specific artist
        
        Args:
            artist: Artist name
            ensure_loaded: Automatically load data if not loaded
            
        Returns:
            List of Song objects by the artist
        """
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return self._songs_by_artist.get(artist, []).copy()
    
    def get_songs_by_genre(self, genre: str, ensure_loaded: bool = True) -> List[Song]:
        """
        Get all songs by specific genre
        
        Args:
            genre: Genre name
            ensure_loaded: Automatically load data if not loaded
            
        Returns:
            List of Song objects in the genre
        """
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return self._songs_by_genre.get(genre, []).copy()
    
    def get_unique_artists(self, ensure_loaded: bool = True) -> Set[str]:
        """Get set of all unique artists"""
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return set(self._songs_by_artist.keys())
    
    def get_unique_genres(self, ensure_loaded: bool = True) -> Set[str]:
        """Get set of all unique genres"""
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        return set(self._songs_by_genre.keys())
    
    def search_songs(self, query: str, search_fields: List[str] = None, ensure_loaded: bool = True) -> List[Song]:
        """
        Search songs by query string
        
        Args:
            query: Search query
            search_fields: Fields to search in ['title', 'artist', 'album', 'genre']
            ensure_loaded: Automatically load data if not loaded
            
        Returns:
            List of matching Song objects
        """
        if ensure_loaded and not self._is_loaded:
            self.load_data()
        
        if search_fields is None:
            search_fields = ['title', 'artist', 'album']
        
        query_lower = query.lower()
        matching_songs = []
        
        for song in self._songs:
            for field in search_fields:
                field_value = getattr(song, field, '').lower()
                if query_lower in field_value:
                    matching_songs.append(song)
                    break  # Avoid duplicates if multiple fields match
        
        return matching_songs
    
    def get_stats(self) -> Optional[DataLoadStats]:
        """Get loading statistics"""
        return self._load_stats
    
    def is_loaded(self) -> bool:
        """Check if data is loaded"""
        return self._is_loaded
    
    def get_cache_info(self) -> Dict:
        """Get cache information"""
        return {
            "is_loaded": self._is_loaded,
            "total_songs": len(self._songs),
            "cache_timestamp": self._cache_timestamp,
            "memory_usage": {
                "songs_list": len(self._songs),
                "id_index": len(self._songs_by_id),
                "artist_index": len(self._songs_by_artist),
                "genre_index": len(self._songs_by_genre)
            }
        }
    
    # ==================== UTILITY METHODS ====================
    
    def validate_data_integrity(self) -> Dict:
        """
        Validate data integrity and return report
        
        Returns:
            Dictionary with validation results
        """
        if not self._is_loaded:
            return {"error": "Data not loaded"}
        
        issues = []
        
        # Check for duplicate IDs
        id_counts = {}
        for song in self._songs:
            id_counts[song.id] = id_counts.get(song.id, 0) + 1
        
        duplicate_ids = [id for id, count in id_counts.items() if count > 1]
        if duplicate_ids:
            issues.append(f"Duplicate song IDs found: {duplicate_ids}")
        
        # Check index consistency
        if len(self._songs) != len(self._songs_by_id):
            issues.append("ID index size mismatch")
        
        # Check for empty required fields
        empty_title_count = sum(1 for song in self._songs if not song.title.strip())
        empty_artist_count = sum(1 for song in self._songs if not song.artist.strip())
        
        return {
            "total_songs": len(self._songs),
            "duplicate_ids": len(duplicate_ids),
            "empty_titles": empty_title_count,
            "empty_artists": empty_artist_count,
            "issues": issues,
            "is_valid": len(issues) == 0
        }
    
    def export_summary(self) -> Dict:
        """Export comprehensive data summary"""
        if not self._is_loaded:
            return {"error": "Data not loaded"}
        
        # Top artists by song count
        artist_counts = [(artist, len(songs)) for artist, songs in self._songs_by_artist.items()]
        top_artists = sorted(artist_counts, key=lambda x: x[1], reverse=True)[:10]
        
        # Genre distribution
        genre_counts = [(genre, len(songs)) for genre, songs in self._songs_by_genre.items()]
        genre_distribution = sorted(genre_counts, key=lambda x: x[1], reverse=True)
        
        # Rating distribution
        rating_ranges = {"1.0-2.0": 0, "2.0-3.0": 0, "3.0-4.0": 0, "4.0-5.0": 0}
        for song in self._songs:
            if 1.0 <= song.rating < 2.0:
                rating_ranges["1.0-2.0"] += 1
            elif 2.0 <= song.rating < 3.0:
                rating_ranges["2.0-3.0"] += 1
            elif 3.0 <= song.rating < 4.0:
                rating_ranges["3.0-4.0"] += 1
            elif 4.0 <= song.rating <= 5.0:
                rating_ranges["4.0-5.0"] += 1
        
        return {
            "load_stats": self._load_stats.__dict__ if self._load_stats else None,
            "top_artists": top_artists,
            "genre_distribution": genre_distribution,
            "rating_distribution": rating_ranges,
            "year_range": {
                "earliest": min(song.release_year for song in self._songs),
                "latest": max(song.release_year for song in self._songs)
            },
            "cache_info": self.get_cache_info()
        }


# ==================== SINGLETON PATTERN ====================

# Global DataLoader instance for application-wide use
_data_loader_instance = None

def get_data_loader(json_file_path: str = "data/sample_songs.json") -> DataLoader:
    """
    Get singleton DataLoader instance
    
    Args:
        json_file_path: Path to JSON file (only used on first call)
        
    Returns:
        DataLoader instance
    """
    global _data_loader_instance
    if _data_loader_instance is None:
        _data_loader_instance = DataLoader(json_file_path)
    return _data_loader_instance

def reset_data_loader():
    """Reset singleton DataLoader instance (useful for testing)"""
    global _data_loader_instance
    _data_loader_instance = None