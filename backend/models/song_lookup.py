"""
PlayWise - Integrated Song Lookup System using HashMap Implementation
Advanced indexing and search functionality with O(1) lookup performance
Integrated with DataLoader for real song data

Features:
- DataLoader integration for real 100-song dataset
- Dual indexing by song_id and title
- Case-insensitive search
- Collision handling with chaining
- Auto-sync with playlist modifications
- Partial matching and relevance ranking
- Load factor management with dynamic resizing
"""

import hashlib
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

# Import unified Song class and DataLoader
from models.song import Song
from models.data_loader import get_data_loader


@dataclass
class SearchResult:
    """
    Search result with relevance scoring
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    song: Song
    relevance_score: float
    match_type: str  # 'exact', 'partial', 'artist', 'fuzzy'
    matched_field: str  # 'title', 'artist', 'id'


class HashMapNode:
    """
    Node for collision handling using chaining
    
    Time Complexity: O(1) for all operations
    Space Complexity: O(1) per node
    """
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None
    
    def __str__(self):
        return f"HashMapNode({self.key}: {self.value})"


class OptimizedHashMap:
    """
    Custom HashMap implementation with collision handling and dynamic resizing
    
    Features:
    - Chaining for collision resolution
    - Dynamic resizing when load factor > 0.75
    - Custom hash function for string keys
    - Comprehensive debugging support
    """
    
    def __init__(self, initial_capacity=16):
        """
        Initialize HashMap with given capacity
        
        Time Complexity: O(n) where n = initial_capacity
        Space Complexity: O(n)
        """
        self.capacity = initial_capacity
        self.size = 0
        self.buckets = [None] * self.capacity
        self.load_factor_threshold = 0.75
        self.collision_count = 0
        self.resize_count = 0
    
    def _hash(self, key):
        """
        Custom hash function for string keys
        
        Time Complexity: O(k) where k = len(key)
        Space Complexity: O(1)
        
        Uses polynomial rolling hash for better distribution
        """
        if not isinstance(key, str):
            key = str(key)
        
        hash_value = 0
        prime = 31
        
        for char in key.lower():
            hash_value = (hash_value * prime + ord(char)) % self.capacity
        
        return hash_value
    
    def _resize(self):
        """
        Resize HashMap when load factor exceeds threshold
        
        Time Complexity: O(n) where n = current size
        Space Complexity: O(2n) temporary space
        """
        old_buckets = self.buckets
        old_capacity = self.capacity
        
        self.capacity *= 2
        self.size = 0
        self.buckets = [None] * self.capacity
        self.resize_count += 1
        
        # Rehash all existing elements
        for head in old_buckets:
            current = head
            while current:
                self.put(current.key, current.value)
                current = current.next
    
    def put(self, key, value):
        """
        Insert/Update key-value pair
        
        Time Complexity: O(1) average, O(n) worst case
        Space Complexity: O(1)
        """
        if self.size >= self.capacity * self.load_factor_threshold:
            self._resize()
        
        index = self._hash(key)
        
        if not self.buckets[index]:
            # No collision
            self.buckets[index] = HashMapNode(key, value)
            self.size += 1
        else:
            # Handle collision - check if key exists
            current = self.buckets[index]
            while current:
                if current.key == key:
                    # Update existing key
                    current.value = value
                    return
                if not current.next:
                    break
                current = current.next
            
            # Add new node at end of chain
            current.next = HashMapNode(key, value)
            self.size += 1
            self.collision_count += 1
    
    def get(self, key):
        """
        Retrieve value by key
        
        Time Complexity: O(1) average, O(n) worst case
        Space Complexity: O(1)
        """
        index = self._hash(key)
        current = self.buckets[index]
        
        while current:
            if current.key == key:
                return current.value
            current = current.next
        
        return None
    
    def delete(self, key):
        """
        Delete key-value pair
        
        Time Complexity: O(1) average, O(n) worst case
        Space Complexity: O(1)
        """
        index = self._hash(key)
        current = self.buckets[index]
        
        if not current:
            return False
        
        if current.key == key:
            self.buckets[index] = current.next
            self.size -= 1
            return True
        
        while current.next:
            if current.next.key == key:
                current.next = current.next.next
                self.size -= 1
                return True
            current = current.next
        
        return False
    
    def get_load_factor(self):
        """Get current load factor"""
        return self.size / self.capacity if self.capacity > 0 else 0
    
    def get_debug_info(self):
        """Get debugging information"""
        return {
            'size': self.size,
            'capacity': self.capacity,
            'load_factor': self.get_load_factor(),
            'collision_count': self.collision_count,
            'resize_count': self.resize_count,
            'avg_chain_length': self._get_avg_chain_length()
        }
    
    def _get_avg_chain_length(self):
        """Calculate average chain length for performance analysis"""
        total_length = 0
        non_empty_buckets = 0
        
        for bucket in self.buckets:
            if bucket:
                length = 0
                current = bucket
                while current:
                    length += 1
                    current = current.next
                total_length += length
                non_empty_buckets += 1
        
        return total_length / non_empty_buckets if non_empty_buckets > 0 else 0


class SongLookupSystem:
    """
    Advanced Song Lookup System with DataLoader integration
    
    Features:
    - DataLoader integration for real song data
    - O(1) lookup by song_id and title
    - Case-insensitive search
    - Partial matching with relevance scoring
    - Artist-based lookup
    - Auto-sync with playlist modifications
    """
    
    def __init__(self, data_loader=None):
        """
        Initialize lookup system with DataLoader integration
        
        Time Complexity: O(n) where n = number of songs
        Space Complexity: O(n)
        
        Args:
            data_loader: DataLoader instance (optional, will use singleton if None)
        """
        # Get DataLoader instance
        self.data_loader = data_loader or get_data_loader()
        
        # Initialize hash maps
        self.id_index = OptimizedHashMap(64)          # id -> Song
        self.title_index = OptimizedHashMap(64)       # title.lower() -> Song
        self.artist_index = OptimizedHashMap(64)      # artist.lower() -> List[Song]
        self.partial_title_index = OptimizedHashMap(128)  # partial_title -> List[Song]
        
        # Metadata
        self.total_songs = 0
        self.last_updated = datetime.now()
        self.search_stats = {
            'total_searches': 0,
            'exact_matches': 0,
            'partial_matches': 0,
            'no_matches': 0
        }
        
        # Load songs from DataLoader
        self._initialize_from_data_loader()
    
    def _initialize_from_data_loader(self):
        """
        Load and index all songs from DataLoader
        
        Time Complexity: O(n * k) where n = songs, k = avg title length
        Space Complexity: O(n)
        """
        try:
            # Get all songs from DataLoader
            songs = self.data_loader.get_all_songs()
            
            print(f"🔄 Initializing HashMap lookup system with {len(songs)} songs...")
            
            # Index all songs
            for song in songs:
                self._add_song_to_indexes(song)
            
            self.total_songs = len(songs)
            self.last_updated = datetime.now()
            
            print(f"✅ HashMap system initialized with {self.total_songs} songs")
            print(f"   - ID index: {self.id_index.size} entries")
            print(f"   - Title index: {self.title_index.size} entries")
            print(f"   - Artist index: {self.artist_index.size} entries")
            print(f"   - Partial index: {self.partial_title_index.size} entries")
            
        except Exception as e:
            print(f"❌ Error initializing from DataLoader: {e}")
            self.total_songs = 0
    
    def _add_song_to_indexes(self, song: Song):
        """
        Add song to all relevant indexes
        
        Time Complexity: O(k) where k = average length of title/artist
        Space Complexity: O(1)
        
        Args:
            song: Song object to index
        """
        # Add to primary indexes (using unified Song.id field)
        self.id_index.put(song.id, song)
        self.title_index.put(song.title.lower(), song)
        
        # Add to artist index (supports multiple songs per artist)
        artist_key = song.artist.lower()
        artist_songs = self.artist_index.get(artist_key) or []
        artist_songs.append(song)
        self.artist_index.put(artist_key, artist_songs)
        
        # Add to partial title index for fuzzy search
        self._add_to_partial_index(song)
    
    def add_song(self, song: Song):
        """
        Add new song to indexes (for dynamic updates)
        
        Time Complexity: O(k) where k = average length of title/artist
        Space Complexity: O(1)
        
        Args:
            song: Song object to index
        
        Returns:
            bool: True if successful, False if song_id already exists
        """
        # Check for duplicate ID
        if self.id_index.get(song.id):
            return False
        
        self._add_song_to_indexes(song)
        
        self.total_songs += 1
        self.last_updated = datetime.now()
        return True
    
    def _add_to_partial_index(self, song: Song):
        """
        Add song to partial title index for substring matching
        
        Time Complexity: O(n²) where n = len(title)
        Space Complexity: O(n²)
        """
        title = song.title.lower()
        words = re.findall(r'\w+', title)
        
        # Index individual words
        for word in words:
            if len(word) >= 2:  # Ignore single characters
                word_songs = self.partial_title_index.get(word) or []
                if song not in word_songs:
                    word_songs.append(song)
                    self.partial_title_index.put(word, word_songs)
        
        # Index word combinations for better matching
        for i in range(len(words)):
            for j in range(i + 1, min(i + 3, len(words) + 1)):  # Max 2-word combinations
                phrase = ' '.join(words[i:j])
                if len(phrase) >= 3:
                    phrase_songs = self.partial_title_index.get(phrase) or []
                    if song not in phrase_songs:
                        phrase_songs.append(song)
                        self.partial_title_index.put(phrase, phrase_songs)
    
    def get_by_id(self, song_id):
        """
        Get song by ID - O(1) lookup
        
        Time Complexity: O(1) average
        Space Complexity: O(1)
        """
        self.search_stats['total_searches'] += 1
        result = self.id_index.get(song_id)
        
        if result:
            self.search_stats['exact_matches'] += 1
        else:
            self.search_stats['no_matches'] += 1
        
        return result
    
    def get_by_title(self, title, exact=True):
        """
        Get song by title with exact or fuzzy matching
        
        Time Complexity: O(1) for exact, O(k) for fuzzy where k = matches
        Space Complexity: O(1) for exact, O(k) for fuzzy
        """
        self.search_stats['total_searches'] += 1
        
        if exact:
            result = self.title_index.get(title.lower())
            if result:
                self.search_stats['exact_matches'] += 1
                return [SearchResult(result, 1.0, 'exact', 'title')]
            else:
                self.search_stats['no_matches'] += 1
                return []
        else:
            return self._fuzzy_title_search(title)
    
    def get_by_artist(self, artist):
        """
        Get all songs by artist
        
        Time Complexity: O(1) average
        Space Complexity: O(k) where k = number of songs by artist
        """
        self.search_stats['total_searches'] += 1
        songs = self.artist_index.get(artist.lower()) or []
        
        if songs:
            self.search_stats['exact_matches'] += 1
            return [SearchResult(song, 1.0, 'exact', 'artist') for song in songs]
        else:
            self.search_stats['no_matches'] += 1
            return []
    
    def _fuzzy_title_search(self, query):
        """
        Perform fuzzy search on song titles
        
        Time Complexity: O(n * m) where n = matches, m = avg title length
        Space Complexity: O(n)
        """
        query = query.lower().strip()
        results = []
        seen_songs = set()
        
        # Direct word matching
        words = re.findall(r'\w+', query)
        for word in words:
            if len(word) >= 2:
                matches = self.partial_title_index.get(word) or []
                for song in matches:
                    if song.id not in seen_songs:
                        relevance = self._calculate_relevance(query, song.title.lower())
                        results.append(SearchResult(song, relevance, 'partial', 'title'))
                        seen_songs.add(song.id)
        
        # Phrase matching
        if len(query) >= 3:
            matches = self.partial_title_index.get(query) or []
            for song in matches:
                if song.id not in seen_songs:
                    relevance = self._calculate_relevance(query, song.title.lower())
                    results.append(SearchResult(song, relevance, 'partial', 'title'))
                    seen_songs.add(song.id)
        
        # Sort by relevance score
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        if results:
            self.search_stats['partial_matches'] += 1
        else:
            self.search_stats['no_matches'] += 1
        
        return results
    
    def _calculate_relevance(self, query, title):
        """
        Calculate relevance score for fuzzy matching
        
        Time Complexity: O(n * m) where n, m = string lengths
        Space Complexity: O(1)
        """
        if query == title:
            return 1.0
        
        score = 0.0
        
        # Check if title starts with query
        if title.startswith(query):
            score = 0.9
        # Check if query is contained in title
        elif query in title:
            score = 0.7
            
            # Bonus for word boundary matches
            if re.search(r'\b' + re.escape(query) + r'\b', title):
                score = 0.8
        
        # Length ratio bonus (prefer shorter titles for same match quality)
        if score > 0:
            length_ratio = len(query) / len(title)
            score += min(0.1, length_ratio * 0.1)
        
        return min(1.0, score)
    
    def search(self, query, search_type='auto', limit=10):
        """
        Universal search interface with automatic type detection
        
        Time Complexity: O(1) for exact, O(k) for fuzzy
        Space Complexity: O(k) where k = results
        """
        if not query:
            return []
        
        results = []
        
        if search_type == 'auto':
            # Try ID first (if query looks like an ID)
            if query.isdigit() or (isinstance(query, str) and query.isalnum()):
                try:
                    song_id = int(query)
                    song = self.get_by_id(song_id)
                    if song:
                        return [SearchResult(song, 1.0, 'exact', 'id')]
                except ValueError:
                    pass
            
            # Try exact title match
            exact_results = self.get_by_title(query, exact=True)
            if exact_results:
                return exact_results[:limit]
            
            # Try artist match
            artist_results = self.get_by_artist(query)
            if artist_results:
                results.extend(artist_results)
            
            # Try fuzzy title search
            fuzzy_results = self.get_by_title(query, exact=False)
            results.extend(fuzzy_results)
        
        elif search_type == 'id':
            try:
                song_id = int(query)
                song = self.get_by_id(song_id)
                if song:
                    results = [SearchResult(song, 1.0, 'exact', 'id')]
            except ValueError:
                pass
        
        elif search_type == 'title':
            results = self.get_by_title(query, exact=False)
        
        elif search_type == 'artist':
            results = self.get_by_artist(query)
        
        # Remove duplicates and sort by relevance
        seen = set()
        unique_results = []
        for result in results:
            if result.song.id not in seen:
                unique_results.append(result)
                seen.add(result.song.id)
        
        unique_results.sort(key=lambda x: x.relevance_score, reverse=True)
        return unique_results[:limit]
    
    def refresh_from_data_loader(self):
        """
        Refresh indexes from DataLoader (useful after data updates)
        
        Time Complexity: O(n * k) where n = songs, k = avg title length
        Space Complexity: O(n)
        """
        # Clear existing indexes
        self.id_index = OptimizedHashMap(64)
        self.title_index = OptimizedHashMap(64)
        self.artist_index = OptimizedHashMap(64)
        self.partial_title_index = OptimizedHashMap(128)
        
        # Reload from DataLoader
        self._initialize_from_data_loader()
    
    def get_debug_info(self):
        """
        Get comprehensive debugging information
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return {
            'total_songs': self.total_songs,
            'last_updated': self.last_updated,
            'search_stats': self.search_stats.copy(),
            'data_loader_info': {
                'is_loaded': self.data_loader.is_loaded(),
                'data_source': self.data_loader.json_file_path,
                'cache_info': self.data_loader.get_cache_info()
            },
            'index_info': {
                'id_index': self.id_index.get_debug_info(),
                'title_index': self.title_index.get_debug_info(),
                'artist_index': self.artist_index.get_debug_info(),
                'partial_index': self.partial_title_index.get_debug_info()
            },
            'avg_load_factor': (
                self.id_index.get_load_factor() + 
                self.title_index.get_load_factor() + 
                self.artist_index.get_load_factor()
            ) / 3
        }
    
    def get_performance_metrics(self):
        """
        Get performance metrics for optimization
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        total_searches = self.search_stats['total_searches']
        if total_searches == 0:
            return {
                'hit_rate': 0.0,
                'miss_rate': 0.0,
                'exact_match_rate': 0.0,
                'partial_match_rate': 0.0,
                'avg_load_factor': (
                    self.id_index.get_load_factor() +
                    self.title_index.get_load_factor() +
                    self.artist_index.get_load_factor()
                ) / 3
            }
        
        hit_rate = (self.search_stats['exact_matches'] + 
                   self.search_stats['partial_matches']) / total_searches
        miss_rate = self.search_stats['no_matches'] / total_searches
        
        return {
            'hit_rate': hit_rate,
            'miss_rate': miss_rate,
            'exact_match_rate': self.search_stats['exact_matches'] / total_searches,
            'partial_match_rate': self.search_stats['partial_matches'] / total_searches,
            'avg_load_factor': (
                self.id_index.get_load_factor() + 
                self.title_index.get_load_factor() + 
                self.artist_index.get_load_factor()
            ) / 3,
            'data_loader_integration': {
                'songs_loaded': self.total_songs,
                'data_source': self.data_loader.json_file_path,
                'last_refresh': self.last_updated.isoformat()
            }
        }


# Integration utility functions
def create_lookup_system_with_data(json_file_path: str = "data/sample_songs.json") -> SongLookupSystem:
    """
    Factory function to create lookup system with specific data file
    
    Args:
        json_file_path: Path to JSON song data file
        
    Returns:
        SongLookupSystem: Configured lookup system
    """
    from backend.models.data_loader import DataLoader
    data_loader = DataLoader(json_file_path)
    data_loader.load_data()  # Force load
    return SongLookupSystem(data_loader)


def demo_integrated_lookup_system():
    """
    Demo function showing DataLoader integration
    """
    print("=== PlayWise Integrated HashMap Lookup System Demo ===\n")
    
    try:
        # Initialize lookup system with DataLoader
        lookup_system = SongLookupSystem()
        
        print(f"📊 System Statistics:")
        debug_info = lookup_system.get_debug_info()
        print(f"   Total Songs Indexed: {debug_info['total_songs']}")
        print(f"   Data Source: {debug_info['data_loader_info']['data_source']}")
        print(f"   Average Load Factor: {debug_info['avg_load_factor']:.3f}")
        print()
        
        # Demo searches
        print("🔍 Search Examples:")
        
        # Search by ID (if available)
        song_by_id = lookup_system.get_by_id(1)
        if song_by_id:
            print(f"   ID Search (1): {song_by_id}")
        
        # Get all unique artists from DataLoader
        artists = lookup_system.data_loader.get_unique_artists()
        if artists:
            first_artist = list(artists)[0]
            artist_results = lookup_system.get_by_artist(first_artist)
            print(f"   Artist Search ('{first_artist}'): {len(artist_results)} songs found")
            if artist_results:
                print(f"      First result: {artist_results[0].song}")
        
        # Universal search
        search_results = lookup_system.search("classical", limit=3)
        print(f"   Universal Search ('classical'): {len(search_results)} results")
        for i, result in enumerate(search_results[:3], 1):
            print(f"      {i}. {result.song} (Score: {result.relevance_score:.2f})")
        
        print()
        
        # Performance metrics
        print("📈 Performance Metrics:")
        metrics = lookup_system.get_performance_metrics()
        print(f"   Songs Loaded: {metrics['data_loader_integration']['songs_loaded']}")
        print(f"   Data Source: {metrics['data_loader_integration']['data_source']}")
        print(f"   Average Load Factor: {metrics['avg_load_factor']:.3f}")
        
        return lookup_system
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("   Make sure your JSON file is available and properly formatted")
        return None


if __name__ == "__main__":
    demo_integrated_lookup_system()