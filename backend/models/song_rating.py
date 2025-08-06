"""
PlayWise - Integrated Song Rating Tree with DataLoader
Binary Search Tree implementation integrated with real song data

Integration Features:
- DataLoader integration for real 100-song dataset
- Works with unified Song class structure
- Compatible with other PlayWise modules (HashMap, Stack, Sorting)
- Rating-based organization with real song data
- Cross-module data consistency and validation
"""

from typing import List, Optional, Tuple, Any, Dict
import json
from datetime import datetime

# Import unified Song class and DataLoader
from models.song import Song
from models.data_loader import get_data_loader



class RatingNode:
    """
    BST Node representing a rating bucket with DataLoader integration.
    Each node stores a rating (1-5) and songs from DataLoader with that rating.
    
    Enhanced for DataLoader integration:
    - Validates songs against DataLoader schema
    - Maintains song metadata consistency
    - Supports real song data operations
    """
    
    def __init__(self, rating: float):
        if not (1.0 <= rating <= 5.0):
            raise ValueError("Rating must be between 1.0 and 5.0 stars")
        
        self.rating = rating
        self.songs = []  # List of Song objects from DataLoader
        self.song_id_map = {}  # song_id -> Song object for O(1) lookup
        self.left = None
        self.right = None
        self.height = 1  # For AVL balancing
    
    def add_song(self, song: Song) -> bool:
        """
        Add a song to this rating bucket with DataLoader validation
        
        Args:
            song: Song object from DataLoader
            
        Returns:
            bool: True if added, False if song already exists
            
        Time: O(1), Space: O(1)
        """
        if not self._validate_song(song):
            return False
            
        if song.id in self.song_id_map:
            return False  # Song already exists in this rating
        
        self.songs.append(song)
        self.song_id_map[song.id] = song
        return True
    
    def _validate_song(self, song: Song) -> bool:
        """Validate song object against DataLoader schema"""
        try:
            # Check required fields
            if not hasattr(song, 'id') or song.id is None:
                return False
            if not hasattr(song, 'title') or not song.title:
                return False
            if not hasattr(song, 'artist') or not song.artist:
                return False
            if not hasattr(song, 'rating') or song.rating is None:
                return False
            
            # Validate rating matches this node
            song_rating = float(song.rating)
            if abs(song_rating - self.rating) > 0.01:  # Allow small floating point differences
                return False
                
            return True
        except (ValueError, TypeError):
            return False
    
    def remove_song(self, song_id) -> Optional[Song]:
        """Remove a song from this rating bucket"""
        if song_id not in self.song_id_map:
            return None
        
        song = self.song_id_map.pop(song_id)
        self.songs.remove(song)
        return song
    
    def get_song(self, song_id) -> Optional[Song]:
        """Get a song from this rating bucket"""
        return self.song_id_map.get(song_id)
    
    def get_all_songs(self) -> List[Song]:
        """Get all songs in this rating bucket"""
        return self.songs.copy()
    
    def get_song_count(self) -> int:
        """Get number of songs in this rating bucket"""
        return len(self.songs)
    
    def is_empty(self) -> bool:
        """Check if this rating bucket is empty"""
        return len(self.songs) == 0


class IntegratedSongRatingTree:
    """
    DataLoader-Integrated AVL-balanced Binary Search Tree for managing songs by ratings.
    
    Enhanced Integration Features:
    - DataLoader integration for real 100-song dataset
    - Cross-module compatibility with HashMap and Stack systems
    - Unified Song class usage with validation
    - Real-world performance tracking with actual song data
    - Automatic data refresh and sync capabilities
    
    Overall Time Complexities:
    - Insert song: O(log n) where n is number of unique ratings
    - Delete song: O(log n + k) where k is songs in rating bucket
    - Search by rating: O(log n)
    - Range query: O(log n + m) where m is results
    - DataLoader sync: O(n) where n is total songs
    
    Space Complexity: O(n + total_songs) where n is unique ratings
    """
    
    def __init__(self, data_loader=None, auto_populate: bool = False):
        """
        Initialize rating tree with DataLoader integration
        
        Args:
            data_loader: DataLoader instance (optional, will use singleton if None)
            auto_populate: Whether to populate with songs from DataLoader
            
        Time Complexity: O(1) or O(n log n) if auto_populate=True
        Space Complexity: O(n) where n = songs if auto_populate=True
        """
        # DataLoader integration
        self.data_loader = data_loader or get_data_loader()
        
        # Core BST structure
        self.root = None
        self.total_songs = 0
        self.unique_ratings = 0
        
        # DataLoader-specific tracking
        self.data_stats = {
            'songs_from_dataloader': 0,
            'valid_songs_processed': 0,
            'invalid_songs_skipped': 0,
            'last_dataloader_sync': None,
            'rating_distribution_from_data': {}
        }
        
        # Performance metrics
        self.performance_metrics = {
            'total_operations': 0,
            'dataloader_sync_time': 0.0,
            'avg_insert_time': 0.0,
            'avg_search_time': 0.0
        }
        
        if self.enable_analytics:
            print(f"🌳 IntegratedSongRatingTree initialized with DataLoader: {'✓' if self.data_loader else '✗'}")
        
        # Auto-populate with DataLoader songs if requested
        if auto_populate and self.data_loader:
            self._populate_from_dataloader()
    
    @property
    def enable_analytics(self) -> bool:
        """Enable analytics by default for integrated version"""
        return True
    
    def _populate_from_dataloader(self, max_songs: int = None):
        """
        Populate BST with songs from DataLoader
        
        Args:
            max_songs: Maximum number of songs to load (None for all)
            
        Time Complexity: O(n log n) where n = number of songs
        Space Complexity: O(n)
        """
        if not self.data_loader:
            print("⚠️ No DataLoader available for population")
            return
        
        try:
            start_time = datetime.now()
            
            # Get songs from DataLoader
            all_songs = self.data_loader.get_all_songs()
            songs_to_process = all_songs[:max_songs] if max_songs else all_songs
            
            print(f"🔄 Populating BST with {len(songs_to_process)} songs from DataLoader...")
            
            # Insert songs into BST
            successful_inserts = 0
            failed_inserts = 0
            
            for song in songs_to_process:
                try:
                    # Ensure song has a valid rating
                    if not hasattr(song, 'rating') or song.rating is None:
                        song.rating = 3.0  # Default rating
                    
                    rating = float(song.rating)
                    
                    # Clamp rating to valid range
                    rating = max(1.0, min(5.0, rating))
                    
                    if self.insert_song(song, rating):
                        successful_inserts += 1
                        
                        # Track rating distribution
                        rating_key = str(rating)
                        self.data_stats['rating_distribution_from_data'][rating_key] = \
                            self.data_stats['rating_distribution_from_data'].get(rating_key, 0) + 1
                    else:
                        failed_inserts += 1
                        
                except Exception as e:
                    print(f"❌ Error processing song {getattr(song, 'title', 'Unknown')}: {e}")
                    failed_inserts += 1
            
            # Update statistics
            operation_time = (datetime.now() - start_time).total_seconds()
            self.data_stats['songs_from_dataloader'] = successful_inserts
            self.data_stats['valid_songs_processed'] = successful_inserts
            self.data_stats['invalid_songs_skipped'] = failed_inserts
            self.data_stats['last_dataloader_sync'] = datetime.now().isoformat()
            self.performance_metrics['dataloader_sync_time'] = operation_time
            
            print(f"✅ BST populated: {successful_inserts} songs added, {failed_inserts} failed")
            print(f"   Time taken: {operation_time:.3f} seconds")
            print(f"   Unique ratings: {self.unique_ratings}")
            
        except Exception as e:
            print(f"❌ Error populating from DataLoader: {e}")
    
    def insert_song(self, song: Song, rating: float = None) -> bool:
        """
        Insert a song with DataLoader integration and validation
        
        Args:
            song: Song object from DataLoader
            rating: Rating (1.0-5.0 stars), uses song.rating if None
            
        Returns:
            bool: True if inserted successfully
            
        Time: O(log n) where n is number of unique ratings
        Space: O(log n) for recursion stack
        """
        start_time = datetime.now()
        
        # Use song's rating if not provided
        if rating is None:
            if hasattr(song, 'rating') and song.rating is not None:
                rating = float(song.rating)
            else:
                rating = 3.0  # Default rating
        
        # Validate rating range
        if not (1.0 <= rating <= 5.0):
            rating = max(1.0, min(5.0, rating))  # Clamp to valid range
        
        # Validate song object
        if not self._validate_dataloader_song(song):
            self.data_stats['invalid_songs_skipped'] += 1
            return False
        
        # Perform insertion
        result, self.root = self._insert_recursive(self.root, song, rating)
        if result:
            self.total_songs += 1
            self.data_stats['valid_songs_processed'] += 1
        
        # Update performance metrics
        operation_time = (datetime.now() - start_time).total_seconds()
        self._update_performance_metric('avg_insert_time', operation_time)
        self.performance_metrics['total_operations'] += 1
        
        return result
    
    def _validate_dataloader_song(self, song: Song) -> bool:
        """
        Validate song object from DataLoader
        
        Args:
            song: Song object to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # Check required fields matching DataLoader schema
            required_fields = ['id', 'title', 'artist']
            for field in required_fields:
                if not hasattr(song, field) or getattr(song, field) is None:
                    return False
            
            # Validate basic data types
            if not isinstance(song.title, str) or not song.title.strip():
                return False
            if not isinstance(song.artist, str) or not song.artist.strip():
                return False
            
            # Validate optional fields
            if hasattr(song, 'duration'):
                try:
                    duration = int(song.duration)
                    if duration <= 0:
                        return False
                except (ValueError, TypeError):
                    return False
            
            if hasattr(song, 'rating'):
                try:
                    rating = float(song.rating)
                    if not (0.0 <= rating <= 5.0):
                        return False
                except (ValueError, TypeError):
                    return False
            
            return True
            
        except Exception:
            return False
    
    def populate_with_dataloader_ratings(self, rating_filter: List[float] = None) -> Dict[str, Any]:
        """
        Populate BST with songs filtered by specific ratings from DataLoader
        
        Args:
            rating_filter: List of ratings to include (None for all ratings)
            
        Returns:
            Dict: Population statistics
            
        Time Complexity: O(n log n) where n = filtered songs
        Space Complexity: O(n)
        """
        if not self.data_loader:
            return {'error': 'No DataLoader available'}
        
        try:
            start_time = datetime.now()
            
            # Get all songs from DataLoader
            all_songs = self.data_loader.get_all_songs()
            
            # Filter by rating if specified
            if rating_filter:
                filtered_songs = []
                for song in all_songs:
                    song_rating = getattr(song, 'rating', 3.0)
                    if any(abs(song_rating - target) < 0.1 for target in rating_filter):
                        filtered_songs.append(song)
                songs_to_add = filtered_songs
            else:
                songs_to_add = all_songs
            
            # Insert filtered songs
            stats = {
                'total_available': len(all_songs),
                'filtered_count': len(songs_to_add),
                'successful_inserts': 0,
                'failed_inserts': 0,
                'rating_filter': rating_filter
            }
            
            for song in songs_to_add:
                if self.insert_song(song):
                    stats['successful_inserts'] += 1
                else:
                    stats['failed_inserts'] += 1
            
            operation_time = (datetime.now() - start_time).total_seconds()
            stats['operation_time_seconds'] = operation_time
            
            print(f"📊 Rating-filtered population: {stats['successful_inserts']}/{stats['filtered_count']} songs added")
            return stats
            
        except Exception as e:
            return {'error': str(e)}
    
    def sync_with_dataloader(self) -> Dict[str, Any]:
        """
        Synchronize BST with current DataLoader state
        
        Returns:
            Dict: Sync results and statistics
            
        Time Complexity: O(n log n) where n = total songs
        Space Complexity: O(n)
        """
        if not self.data_loader:
            return {'error': 'No DataLoader available'}
        
        try:
            start_time = datetime.now()
            
            # Get current state
            old_song_count = self.total_songs
            old_unique_ratings = self.unique_ratings
            
            # Clear and repopulate
            self._clear_tree()
            self._populate_from_dataloader()
            
            sync_time = (datetime.now() - start_time).total_seconds()
            
            sync_results = {
                'sync_successful': True,
                'old_song_count': old_song_count,
                'new_song_count': self.total_songs,
                'old_unique_ratings': old_unique_ratings,
                'new_unique_ratings': self.unique_ratings,
                'sync_time_seconds': sync_time,
                'data_source': getattr(self.data_loader, 'json_file_path', 'Unknown')
            }
            
            print(f"🔄 DataLoader sync completed: {self.total_songs} songs, {self.unique_ratings} unique ratings")
            return sync_results
            
        except Exception as e:
            return {'error': str(e), 'sync_successful': False}
    
    def _clear_tree(self):
        """Clear the entire BST"""
        self.root = None
        self.total_songs = 0
        self.unique_ratings = 0
    
    def get_songs_by_dataloader_criteria(self, genre: str = None, artist: str = None, 
                                       min_duration: int = None, max_duration: int = None) -> List[Song]:
        """
        Get songs matching DataLoader-based criteria
        
        Args:
            genre: Filter by genre
            artist: Filter by artist
            min_duration: Minimum duration in seconds
            max_duration: Maximum duration in seconds
            
        Returns:
            List[Song]: Matching songs
            
        Time Complexity: O(n) where n = total songs
        Space Complexity: O(k) where k = matching songs
        """
        all_songs = []
        self._collect_all_songs(self.root, all_songs)
        
        filtered_songs = []
        for song in all_songs:
            # Apply filters
            if genre and getattr(song, 'genre', '') != genre:
                continue
            if artist and getattr(song, 'artist', '') != artist:
                continue
            if min_duration and getattr(song, 'duration', 0) < min_duration:
                continue
            if max_duration and getattr(song, 'duration', 999999) > max_duration:
                continue
            
            filtered_songs.append(song)
        
        return filtered_songs
    
    def _collect_all_songs(self, node: Optional[RatingNode], song_list: List[Song]):
        """Recursively collect all songs from the tree"""
        if node:
            song_list.extend(node.get_all_songs())
            self._collect_all_songs(node.left, song_list)
            self._collect_all_songs(node.right, song_list)
    
    def get_comprehensive_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive statistics with DataLoader integration metrics
        
        Returns:
            Dict: Complete statistics including DataLoader data
            
        Time Complexity: O(n) where n = total songs
        Space Complexity: O(k) where k = unique values
        """
        base_stats = self.get_rating_statistics()
        
        # Add DataLoader-specific statistics
        dataloader_stats = {
            'dataloader_integration': {
                'enabled': self.data_loader is not None,
                'data_source': getattr(self.data_loader, 'json_file_path', 'Unknown'),
                'songs_from_dataloader': self.data_stats['songs_from_dataloader'],
                'valid_songs_processed': self.data_stats['valid_songs_processed'],
                'invalid_songs_skipped': self.data_stats['invalid_songs_skipped'],
                'last_sync': self.data_stats['last_dataloader_sync'],
                'rating_distribution': self.data_stats['rating_distribution_from_data']
            },
            'performance_metrics': self.performance_metrics.copy()
        }
        
        if self.data_loader:
            try:
                # Add DataLoader information
                dataloader_stats['dataloader_integration'].update({
                    'total_available_songs': len(self.data_loader.get_all_songs()),
                    'is_loaded': self.data_loader.is_loaded(),
                    'unique_artists': len(self.data_loader.get_unique_artists()),
                    'unique_genres': len(self.data_loader.get_unique_genres()) if hasattr(self.data_loader, 'get_unique_genres') else 0
                })
            except Exception as e:
                dataloader_stats['dataloader_integration']['error'] = str(e)
        
        # Content analysis with real data
        if self.total_songs > 0:
            all_songs = []
            self._collect_all_songs(self.root, all_songs)
            
            content_analysis = {
                'artist_distribution': self._analyze_field_distribution(all_songs, 'artist'),
                'genre_distribution': self._analyze_field_distribution(all_songs, 'genre'),
                'album_distribution': self._analyze_field_distribution(all_songs, 'album'),
                'year_distribution': self._analyze_field_distribution(all_songs, 'release_year'),
                'duration_stats': self._analyze_duration_stats(all_songs),
                'play_count_stats': self._analyze_play_stats(all_songs)
            }
            
            dataloader_stats['content_analysis'] = content_analysis
        
        # Merge with base statistics
        base_stats.update(dataloader_stats)
        return base_stats
    
    def _analyze_field_distribution(self, songs: List[Song], field: str) -> Dict[str, int]:
        """Analyze distribution of a specific field"""
        distribution = {}
        for song in songs:
            value = getattr(song, field, 'Unknown')
            distribution[str(value)] = distribution.get(str(value), 0) + 1
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True)[:10])  # Top 10
    
    def _analyze_duration_stats(self, songs: List[Song]) -> Dict[str, float]:
        """Analyze duration statistics"""
        durations = [getattr(song, 'duration', 180) for song in songs]
        if not durations:
            return {}
        
        return {
            'min_duration': min(durations),
            'max_duration': max(durations),
            'avg_duration': sum(durations) / len(durations),
            'total_duration': sum(durations)
        }
    
    def _analyze_play_stats(self, songs: List[Song]) -> Dict[str, float]:
        """Analyze play count statistics"""
        play_counts = [getattr(song, 'plays', 0) for song in songs]
        if not play_counts:
            return {}
        
        return {
            'min_plays': min(play_counts),
            'max_plays': max(play_counts),
            'avg_plays': sum(play_counts) / len(play_counts),
            'total_plays': sum(play_counts)
        }
    
    # Copy core BST methods from original implementation
    def _get_height(self, node: Optional[RatingNode]) -> int:
        """Get height of node for AVL balancing"""
        if not node:
            return 0
        return node.height
    
    def _get_balance(self, node: Optional[RatingNode]) -> int:
        """Get balance factor of node for AVL balancing"""
        if not node:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)
    
    def _update_height(self, node: RatingNode) -> None:
        """Update height of node based on children"""
        node.height = 1 + max(self._get_height(node.left), 
                             self._get_height(node.right))
    
    def _rotate_right(self, y: RatingNode) -> RatingNode:
        """Right rotation for AVL balancing"""
        x = y.left
        T2 = x.right
        
        x.right = y
        y.left = T2
        
        self._update_height(y)
        self._update_height(x)
        
        return x
    
    def _rotate_left(self, x: RatingNode) -> RatingNode:
        """Left rotation for AVL balancing"""
        y = x.right
        T2 = y.left
        
        y.left = x
        x.right = T2
        
        self._update_height(x)
        self._update_height(y)
        
        return y
    
    def _insert_recursive(self, node: Optional[RatingNode], song: Song, rating: float) -> Tuple[bool, RatingNode]:
        """Recursive helper for insertion with AVL balancing"""
        # Step 1: Perform normal BST insertion
        if not node:
            new_node = RatingNode(rating)
            new_node.add_song(song)
            self.unique_ratings += 1
            return True, new_node
        
        if rating < node.rating:
            success, node.left = self._insert_recursive(node.left, song, rating)
        elif rating > node.rating:
            success, node.right = self._insert_recursive(node.right, song, rating)
        else:  # rating == node.rating
            success = node.add_song(song)
            return success, node
        
        if not success:
            return False, node
        
        # Step 2: Update height of current node
        self._update_height(node)
        
        # Step 3: Get balance factor and perform rotations if needed
        balance = self._get_balance(node)
        
        # Left Left Case
        if balance > 1 and rating < node.left.rating:
            return True, self._rotate_right(node)
        
        # Right Right Case
        if balance < -1 and rating > node.right.rating:
            return True, self._rotate_left(node)
        
        # Left Right Case
        if balance > 1 and rating > node.left.rating:
            node.left = self._rotate_left(node.left)
            return True, self._rotate_right(node)
        
        # Right Left Case
        if balance < -1 and rating < node.right.rating:
            node.right = self._rotate_right(node.right)
            return True, self._rotate_left(node)
        
        return True, node
    
    def search_by_rating(self, rating: float) -> List[Song]:
        """Search for all songs with a specific rating"""
        start_time = datetime.now()
        
        if not (1.0 <= rating <= 5.0):
            raise ValueError("Rating must be between 1.0 and 5.0 stars")
        
        node = self._search_node(self.root, rating)
        result = node.get_all_songs() if node else []
        
        # Update performance metrics
        operation_time = (datetime.now() - start_time).total_seconds()
        self._update_performance_metric('avg_search_time', operation_time)
        
        return result
    
    def _search_node(self, node: Optional[RatingNode], rating: float) -> Optional[RatingNode]:
        """Find node with specific rating"""
        if not node or abs(node.rating - rating) < 0.01:  # Allow small floating point differences
            return node
        
        if rating < node.rating:
            return self._search_node(node.left, rating)
        else:
            return self._search_node(node.right, rating)
    
    def get_songs_in_rating_range(self, min_rating: float, max_rating: float) -> List[Song]:
        """Get all songs within a rating range (inclusive)"""
        if not (1.0 <= min_rating <= 5.0) or not (1.0 <= max_rating <= 5.0):
            raise ValueError("Ratings must be between 1.0 and 5.0 stars")
        
        if min_rating > max_rating:
            raise ValueError("min_rating cannot be greater than max_rating")
        
        result = []
        self._range_query_recursive(self.root, min_rating, max_rating, result)
        return result
    
    def _range_query_recursive(self, node: Optional[RatingNode], min_rating: float, 
                             max_rating: float, result: List[Song]) -> None:
        """Recursive helper for range queries"""
        if not node:
            return
        
        # If current rating is in range, add all songs
        if min_rating <= node.rating <= max_rating:
            result.extend(node.get_all_songs())
        
        # Recursively search left subtree if needed
        if min_rating < node.rating:
            self._range_query_recursive(node.left, min_rating, max_rating, result)
        
        # Recursively search right subtree if needed
        if max_rating > node.rating:
            self._range_query_recursive(node.right, min_rating, max_rating, result)
    
    def get_rating_statistics(self) -> Dict[str, Any]:
        """Get basic rating statistics"""
        stats = {
            'total_songs': self.total_songs,
            'unique_ratings': self.unique_ratings,
            'tree_height': self._get_height(self.root),
            'is_balanced': self._check_balanced(self.root)[0],
            'songs_per_rating': {}
        }
        
        # Get songs count per rating
        for rating, songs in self.inorder_traversal():
            stats['songs_per_rating'][rating] = len(songs)
        
        return stats
    
    def _check_balanced(self, node: Optional[RatingNode]) -> Tuple[bool, int]:
        """Check if subtree is balanced and return (is_balanced, height)"""
        if not node:
            return True, 0
        
        left_balanced, left_height = self._check_balanced(node.left)
        if not left_balanced:
            return False, 0
        
        right_balanced, right_height = self._check_balanced(node.right)
        if not right_balanced:
            return False, 0
        
        # Check if current node is balanced
        if abs(left_height - right_height) > 1:
            return False, 0
        
        return True, 1 + max(left_height, right_height)
    
    def inorder_traversal(self) -> List[Tuple[float, List[Song]]]:
        """Inorder traversal of the BST (returns ratings in sorted order)"""
        result = []
        self._inorder_recursive(self.root, result)
        return result
    
    def _inorder_recursive(self, node: Optional[RatingNode], result: List[Tuple[float, List[Song]]]) -> None:
        """Recursive helper for inorder traversal"""
        if node:
            self._inorder_recursive(node.left, result)
            result.append((node.rating, node.get_all_songs()))
            self._inorder_recursive(node.right, result)
    
    def get_top_rated_songs(self, limit: int = 10) -> List[Song]:
        """Get top-rated songs (starts from 5-star, then 4-star, etc.)"""
        top_songs = []
        
        for rating in [5.0, 4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0]:
            songs = self.search_by_rating(rating)
            for song in songs:
                if len(top_songs) >= limit:
                    return top_songs
                top_songs.append(song)
        
        return top_songs
    
    def _update_performance_metric(self, metric_name: str, value: float) -> None:
        """Update running average of performance metrics"""
        current = self.performance_metrics.get(metric_name, 0.0)
        self.performance_metrics[metric_name] = 0.9 * current + 0.1 * value


def demo_integrated_bst():
    """Demo the integrated BST with DataLoader"""
    print("🌳 PlayWise Integrated Song Rating Tree Demo")
    print("=" * 60)
    
    try:
        # Initialize with DataLoader integration
        bst = IntegratedSongRatingTree(auto_populate=True)
        
        print(f"\n📊 Initial BST State:")
        print(f"   Total Songs: {bst.total_songs}")
        print(f"   Unique Ratings: {bst.unique_ratings}")
        print(f"   Tree Height: {bst._get_height(bst.root)}")
        print(f"   DataLoader: {'✓' if bst.data_loader else '✗'}")
        
        # Test DataLoader integration features
        if bst.data_loader:
            print(f"\n🔄 Testing DataLoader Integration:")
            
            # Test rating-based population
            rating_stats = bst.populate_with_dataloader_ratings([4.0, 5.0])
            print(f"   High-rated songs population: {rating_stats}")
            
            # Test criteria-based search
            classical_songs = bst.get_songs_by_dataloader_criteria(genre="Classical")
            print(f"   Classical songs found: {len(classical_songs)}")
            if classical_songs:
                print(f"      Example: {classical_songs[0].title} by {classical_songs[0].artist}")
            
            # Test sync with DataLoader
            sync_results = bst.sync_with_dataloader()
            print(f"   Sync results: {sync_results.get('sync_successful', False)}")
        
        # Test core BST operations with real data
        print(f"\n🔍 Testing BST Operations:")
        
        # Search by rating
        five_star_songs = bst.search_by_rating(5.0)
        print(f"   5-star songs: {len(five_star_songs)}")
        if five_star_songs:
            print(f"      Example: {five_star_songs[0].title} by {five_star_songs[0].artist}")
        
        # Range query
        high_rated = bst.get_songs_in_rating_range(4.0, 5.0)
        print(f"   Songs rated 4.0-5.0: {len(high_rated)}")
        
        # Top rated songs
        top_songs = bst.get_top_rated_songs(5)
        print(f"   Top 5 rated songs:")
        for i, song in enumerate(top_songs, 1):
            rating = getattr(song, 'rating', 0)
            print(f"      {i}. {song.title} by {song.artist} ({rating}★)")
        
        # Comprehensive statistics
        print(f"\n📈 Comprehensive Statistics:")
        stats = bst.get_comprehensive_statistics()
        
        print(f"   Tree Status:")
        for key, value in stats.get('tree_status', {}).items():
            print(f"     {key}: {value}")
        
        if 'dataloader_integration' in stats:
            print(f"   DataLoader Integration:")
            dl_info = stats['dataloader_integration']
            for key, value in dl_info.items():
                if key not in ['rating_distribution', 'error']:  # Skip complex nested data
                    print(f"     {key}: {value}")
        
        if 'content_analysis' in stats:
            print(f"   Content Analysis:")
            content = stats['content_analysis']
            if 'artist_distribution' in content:
                top_artists = list(content['artist_distribution'].items())[:3]
                print(f"     Top artists: {top_artists}")
            if 'duration_stats' in content:
                duration = content['duration_stats']
                print(f"     Avg duration: {duration.get('avg_duration', 0):.1f}s")
        
        print(f"\n✨ Demo completed successfully!")
        return bst
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    demo_integrated_bst()