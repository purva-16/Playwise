"""
Integrated Duplicate Playlist Detection Service
Implements HashSet-based playlist similarity detection using Jaccard index
Integrated with DataLoader for real song data
Author: PlayWise Development Team
Date: 2025

Features:
- DataLoader integration for real song objects
- 80% similarity threshold detection
- Jaccard index calculation for playlist comparison
- Merge suggestion algorithm
- Performance metrics tracking
- Integration with unified Song class
"""

import time
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass
from collections import Counter
from datetime import datetime

# Import unified Song class and DataLoader
from backend.models.song import Song
from backend.models.data_loader import get_data_loader


@dataclass
class Playlist:
    """Represents a playlist with Song objects"""
    id: str
    name: str
    songs: List[Song]  # List of Song objects from DataLoader
    created_date: str
    description: Optional[str] = None
    
    def __post_init__(self):
        """Validate playlist data"""
        if not self.id or not self.name:
            raise ValueError("Playlist must have valid id and name")
        if not isinstance(self.songs, list):
            raise ValueError("Songs must be a list")
        
        # Validate all songs are Song objects
        for song in self.songs:
            if not isinstance(song, Song):
                raise ValueError(f"All songs must be Song objects, got: {type(song)}")
    
    @property
    def song_count(self) -> int:
        """Get number of songs in playlist"""
        return len(self.songs)
    
    @property
    def total_duration(self) -> int:
        """Get total duration of playlist in seconds"""
        return sum(song.duration for song in self.songs)
    
    @property
    def average_rating(self) -> float:
        """Get average rating of songs in playlist"""
        if not self.songs:
            return 0.0
        return sum(song.rating for song in self.songs) / len(self.songs)
    
    def get_artists(self) -> Set[str]:
        """Get unique artists in playlist"""
        return {song.artist for song in self.songs}
    
    def get_genres(self) -> Set[str]:
        """Get unique genres in playlist"""
        return {song.genre for song in self.songs}
    
    @classmethod
    def create_from_song_ids(cls, playlist_id: str, name: str, song_ids: List[int], 
                           data_loader=None, description: str = None) -> 'Playlist':
        """
        Create playlist from song IDs using DataLoader
        
        Args:
            playlist_id: Unique playlist identifier
            name: Playlist name
            song_ids: List of song IDs to include
            data_loader: DataLoader instance (optional)
            description: Optional playlist description
            
        Returns:
            Playlist: New playlist with Song objects
        """
        if data_loader is None:
            data_loader = get_data_loader()
        
        songs = []
        for song_id in song_ids:
            song = data_loader.get_song_by_id(song_id)
            if song:
                songs.append(song)
            else:
                print(f"⚠️  Song ID {song_id} not found in DataLoader")
        
        return cls(
            id=playlist_id,
            name=name,
            songs=songs,
            created_date=datetime.now().isoformat(),
            description=description
        )


@dataclass
class SimilarityResult:
    """Result of playlist similarity comparison"""
    playlist1_id: str
    playlist2_id: str
    similarity_percentage: float
    jaccard_index: float
    common_songs: Set[Song]
    total_unique_songs: int
    is_duplicate: bool
    merge_recommended: bool
    
    # Additional analysis fields
    common_artists: Set[str]
    common_genres: Set[str]
    avg_rating_similarity: float


@dataclass
class PerformanceMetrics:
    """Performance tracking for duplicate detection operations"""
    operation: str
    execution_time: float
    playlists_compared: int
    comparisons_made: int
    duplicates_found: int
    memory_usage_mb: float
    data_source: str  # Added for DataLoader integration


class DuplicatePlaylistDetector:
    """
    HashSet-based duplicate playlist detection system with DataLoader integration
    Uses Jaccard similarity coefficient for comparison
    """
    
    def __init__(self, similarity_threshold: float = 0.8, data_loader=None):
        """
        Initialize duplicate detector with DataLoader integration
        
        Args:
            similarity_threshold: Minimum similarity for duplicate detection (default: 80%)
            data_loader: DataLoader instance (optional, will use singleton if None)
        """
        self.similarity_threshold = similarity_threshold
        self.data_loader = data_loader or get_data_loader()
        
        # Storage for playlists
        self.playlists: Dict[str, Playlist] = {}
        self.playlist_sets: Dict[str, Set[Song]] = {}  # HashSet for each playlist
        self.performance_metrics: List[PerformanceMetrics] = []
        
        print(f"🔄 Duplicate detector initialized with DataLoader")
        print(f"   Data source: {self.data_loader.json_file_path}")
        print(f"   Similarity threshold: {self.similarity_threshold * 100}%")
        print(f"   Available songs: {len(self.data_loader.get_all_songs())}")
        
    def add_playlist(self, playlist: Playlist) -> None:
        """
        Add playlist to the detection system
        
        Args:
            playlist: Playlist object to add
        """
        start_time = time.time()
        
        # Store playlist
        self.playlists[playlist.id] = playlist
        
        # Create HashSet for efficient intersection operations using Song objects
        self.playlist_sets[playlist.id] = set(playlist.songs)
        
        execution_time = time.time() - start_time
        
        # Track performance
        metrics = PerformanceMetrics(
            operation="add_playlist",
            execution_time=execution_time,
            playlists_compared=0,
            comparisons_made=0,
            duplicates_found=0,
            memory_usage_mb=self._estimate_memory_usage(),
            data_source=f"DataLoader ({self.data_loader.json_file_path})"
        )
        self.performance_metrics.append(metrics)
        
        print(f"➕ Added playlist '{playlist.name}' with {len(playlist.songs)} songs")
    
    def add_playlist_from_song_ids(self, playlist_id: str, name: str, song_ids: List[int], 
                                 description: str = None) -> bool:
        """
        Add playlist from song IDs using DataLoader
        
        Args:
            playlist_id: Unique playlist identifier
            name: Playlist name
            song_ids: List of song IDs to include
            description: Optional playlist description
            
        Returns:
            bool: True if successful, False if failed
        """
        try:
            playlist = Playlist.create_from_song_ids(
                playlist_id, name, song_ids, self.data_loader, description
            )
            self.add_playlist(playlist)
            return True
        except Exception as e:
            print(f"❌ Failed to create playlist '{name}': {e}")
            return False
    
    def calculate_jaccard_similarity(self, playlist1_id: str, playlist2_id: str) -> float:
        """
        Calculate Jaccard similarity coefficient between two playlists
        
        Jaccard Index = |A ∩ B| / |A ∪ B|
        
        Args:
            playlist1_id: First playlist ID
            playlist2_id: Second playlist ID
            
        Returns:
            Jaccard similarity coefficient (0.0 to 1.0)
        """
        if playlist1_id not in self.playlist_sets or playlist2_id not in self.playlist_sets:
            raise ValueError("One or both playlists not found")
        
        set1 = self.playlist_sets[playlist1_id]
        set2 = self.playlist_sets[playlist2_id]
        
        # Handle empty playlists
        if len(set1) == 0 and len(set2) == 0:
            return 1.0
        if len(set1) == 0 or len(set2) == 0:
            return 0.0
        
        # Calculate intersection and union using HashSet operations
        intersection = set1.intersection(set2)  # O(min(len(set1), len(set2)))
        union = set1.union(set2)  # O(len(set1) + len(set2))
        
        return len(intersection) / len(union)
    
    def compare_playlists(self, playlist1_id: str, playlist2_id: str) -> SimilarityResult:
        """
        Compare two playlists and return detailed similarity result
        
        Args:
            playlist1_id: First playlist ID
            playlist2_id: Second playlist ID
            
        Returns:
            SimilarityResult with comparison details
        """
        start_time = time.time()
        
        if playlist1_id not in self.playlists or playlist2_id not in self.playlists:
            raise ValueError("One or both playlists not found")
        
        # Calculate Jaccard similarity
        jaccard_index = self.calculate_jaccard_similarity(playlist1_id, playlist2_id)
        similarity_percentage = jaccard_index * 100
        
        # Get common songs and total unique songs
        set1 = self.playlist_sets[playlist1_id]
        set2 = self.playlist_sets[playlist2_id]
        common_songs = set1.intersection(set2)
        total_unique_songs = len(set1.union(set2))
        
        # Analyze additional similarity metrics
        playlist1 = self.playlists[playlist1_id]
        playlist2 = self.playlists[playlist2_id]
        
        common_artists = playlist1.get_artists().intersection(playlist2.get_artists())
        common_genres = playlist1.get_genres().intersection(playlist2.get_genres())
        
        # Calculate rating similarity
        avg_rating_diff = abs(playlist1.average_rating - playlist2.average_rating)
        avg_rating_similarity = max(0, 1 - (avg_rating_diff / 4.0))  # Normalize to 0-1
        
        # Determine if playlists are duplicates
        is_duplicate = similarity_percentage >= (self.similarity_threshold * 100)
        merge_recommended = (is_duplicate and len(common_songs) >= 5 and 
                           len(common_artists) >= 2)
        
        execution_time = time.time() - start_time
        
        # Track performance
        metrics = PerformanceMetrics(
            operation="compare_playlists",
            execution_time=execution_time,
            playlists_compared=2,
            comparisons_made=1,
            duplicates_found=1 if is_duplicate else 0,
            memory_usage_mb=self._estimate_memory_usage(),
            data_source=f"DataLoader ({self.data_loader.json_file_path})"
        )
        self.performance_metrics.append(metrics)
        
        return SimilarityResult(
            playlist1_id=playlist1_id,
            playlist2_id=playlist2_id,
            similarity_percentage=round(similarity_percentage, 2),
            jaccard_index=round(jaccard_index, 4),
            common_songs=common_songs,
            total_unique_songs=total_unique_songs,
            is_duplicate=is_duplicate,
            merge_recommended=merge_recommended,
            common_artists=common_artists,
            common_genres=common_genres,
            avg_rating_similarity=round(avg_rating_similarity, 3)
        )
    
    def find_all_duplicates(self) -> List[SimilarityResult]:
        """
        Find all duplicate playlists in the system
        
        Returns:
            List of SimilarityResult objects for all duplicate pairs
        """
        start_time = time.time()
        duplicates = []
        comparisons_made = 0
        
        playlist_ids = list(self.playlists.keys())
        
        print(f"🔍 Comparing {len(playlist_ids)} playlists for duplicates...")
        
        # Compare all pairs of playlists
        for i in range(len(playlist_ids)):
            for j in range(i + 1, len(playlist_ids)):
                result = self.compare_playlists(playlist_ids[i], playlist_ids[j])
                comparisons_made += 1
                
                if result.is_duplicate:
                    duplicates.append(result)
                    print(f"   🔄 Found duplicate: '{self.playlists[playlist_ids[i]].name}' ↔ '{self.playlists[playlist_ids[j]].name}' ({result.similarity_percentage}% similar)")
        
        execution_time = time.time() - start_time
        
        # Track performance
        metrics = PerformanceMetrics(
            operation="find_all_duplicates",
            execution_time=execution_time,
            playlists_compared=len(playlist_ids),
            comparisons_made=comparisons_made,
            duplicates_found=len(duplicates),
            memory_usage_mb=self._estimate_memory_usage(),
            data_source=f"DataLoader ({self.data_loader.json_file_path})"
        )
        self.performance_metrics.append(metrics)
        
        print(f"✅ Found {len(duplicates)} duplicate pairs in {execution_time:.3f}s")
        
        return duplicates
    
    def suggest_merge(self, playlist1_id: str, playlist2_id: str) -> Dict:
        """
        Generate merge suggestion for two similar playlists
        
        Args:
            playlist1_id: First playlist ID
            playlist2_id: Second playlist ID
            
        Returns:
            Dictionary with merge suggestion details
        """
        if playlist1_id not in self.playlists or playlist2_id not in self.playlists:
            raise ValueError("One or both playlists not found")
        
        playlist1 = self.playlists[playlist1_id]
        playlist2 = self.playlists[playlist2_id]
        
        # Calculate similarity
        similarity_result = self.compare_playlists(playlist1_id, playlist2_id)
        
        # Generate merged playlist details
        set1 = self.playlist_sets[playlist1_id]
        set2 = self.playlist_sets[playlist2_id]
        merged_songs = list(set1.union(set2))
        
        # Calculate merged playlist statistics
        merged_duration = sum(song.duration for song in merged_songs)
        merged_avg_rating = sum(song.rating for song in merged_songs) / len(merged_songs) if merged_songs else 0
        merged_artists = {song.artist for song in merged_songs}
        merged_genres = {song.genre for song in merged_songs}
        
        # Suggest name based on longer or more recent playlist
        suggested_name = (playlist1.name if len(playlist1.songs) >= len(playlist2.songs) 
                         else playlist2.name)
        
        return {
            "similarity_percentage": similarity_result.similarity_percentage,
            "recommended": similarity_result.merge_recommended,
            "merged_playlist": {
                "suggested_name": f"Merged: {suggested_name}",
                "total_songs": len(merged_songs),
                "total_duration_minutes": round(merged_duration / 60, 1),
                "average_rating": round(merged_avg_rating, 2),
                "unique_artists": len(merged_artists),
                "unique_genres": len(merged_genres),
                "songs_from_playlist1": len(set1),
                "songs_from_playlist2": len(set2),
                "common_songs": len(similarity_result.common_songs),
                "new_songs_added": len(merged_songs) - max(len(set1), len(set2))
            },
            "playlists_to_remove": [playlist1_id, playlist2_id],
            "reason": f"Playlists share {similarity_result.similarity_percentage}% similarity",
            "data_source": f"DataLoader ({self.data_loader.json_file_path})"
        }
    
    def create_sample_playlists_from_dataloader(self, num_playlists: int = 5) -> List[str]:
        """
        Create sample playlists from DataLoader for testing
        
        Args:
            num_playlists: Number of sample playlists to create
            
        Returns:
            List[str]: List of created playlist IDs
        """
        songs = self.data_loader.get_all_songs()
        if len(songs) < 10:
            print(f"⚠️  Not enough songs ({len(songs)}) to create meaningful playlists")
            return []
        
        created_playlists = []
        
        try:
            # Get unique artists and genres for playlist creation
            artists = list(self.data_loader.get_unique_artists())
            genres = list(self.data_loader.get_unique_genres())
            
            # Create various types of playlists
            playlist_types = [
                ("Top Rated Classics", lambda s: s.rating >= 4.0),
                ("Long Songs Collection", lambda s: s.duration >= 300),
                ("Recent Additions", lambda s: True),  # Will take first N songs
                ("Popular Tracks", lambda s: s.plays >= 100),
                ("Diverse Mix", lambda s: True)  # Will take random selection
            ]
            
            for i, (name, filter_func) in enumerate(playlist_types[:num_playlists]):
                if i < 2:
                    # Filtered playlists
                    filtered_songs = [s for s in songs if filter_func(s)]
                    selected_songs = filtered_songs[:15] if filtered_songs else songs[:15]
                elif i == 2:
                    # Recent additions (sort by timestamp)
                    sorted_songs = sorted(songs, key=lambda s: s.added_timestamp, reverse=True)
                    selected_songs = sorted_songs[:12]
                elif i == 3:
                    # Popular tracks
                    sorted_songs = sorted(songs, key=lambda s: s.plays, reverse=True)
                    selected_songs = sorted_songs[:10]
                else:
                    # Diverse mix - select from different artists
                    selected_songs = []
                    for artist in artists[:8]:
                        artist_songs = [s for s in songs if s.artist == artist]
                        if artist_songs:
                            selected_songs.extend(artist_songs[:2])
                
                # Create playlist
                playlist_id = f"sample_{i+1}"
                song_ids = [song.id for song in selected_songs]
                
                if self.add_playlist_from_song_ids(playlist_id, name, song_ids):
                    created_playlists.append(playlist_id)
            
            print(f"✅ Created {len(created_playlists)} sample playlists")
            
        except Exception as e:
            print(f"❌ Error creating sample playlists: {e}")
        
        return created_playlists
    
    def get_similarity_matrix(self) -> Dict[str, Dict[str, float]]:
        """
        Generate similarity matrix for all playlists
        
        Returns:
            Dictionary representing similarity matrix
        """
        start_time = time.time()
        matrix = {}
        playlist_ids = list(self.playlists.keys())
        
        for pid1 in playlist_ids:
            matrix[pid1] = {}
            for pid2 in playlist_ids:
                if pid1 == pid2:
                    matrix[pid1][pid2] = 1.0
                elif pid2 in matrix and pid1 in matrix[pid2]:
                    # Use previously calculated similarity (symmetric)
                    matrix[pid1][pid2] = matrix[pid2][pid1]
                else:
                    similarity = self.calculate_jaccard_similarity(pid1, pid2)
                    matrix[pid1][pid2] = round(similarity, 4)
        
        execution_time = time.time() - start_time
        
        # Track performance
        metrics = PerformanceMetrics(
            operation="get_similarity_matrix",
            execution_time=execution_time,
            playlists_compared=len(playlist_ids),
            comparisons_made=len(playlist_ids) * (len(playlist_ids) - 1) // 2,
            duplicates_found=0,
            memory_usage_mb=self._estimate_memory_usage(),
            data_source=f"DataLoader ({self.data_loader.json_file_path})"
        )
        self.performance_metrics.append(metrics)
        
        return matrix
    
    def get_performance_summary(self) -> Dict:
        """
        Get comprehensive performance summary
        
        Returns:
            Dictionary with performance statistics
        """
        if not self.performance_metrics:
            return {
                "message": "No operations performed yet",
                "data_source": self.data_loader.json_file_path,
                "songs_available": len(self.data_loader.get_all_songs())
            }
        
        total_time = sum(m.execution_time for m in self.performance_metrics)
        total_comparisons = sum(m.comparisons_made for m in self.performance_metrics)
        total_duplicates = sum(m.duplicates_found for m in self.performance_metrics)
        
        operation_stats = {}
        for metric in self.performance_metrics:
            op = metric.operation
            if op not in operation_stats:
                operation_stats[op] = {
                    "count": 0,
                    "total_time": 0,
                    "avg_time": 0,
                    "comparisons": 0
                }
            operation_stats[op]["count"] += 1
            operation_stats[op]["total_time"] += metric.execution_time
            operation_stats[op]["comparisons"] += metric.comparisons_made
        
        # Calculate averages
        for op_stat in operation_stats.values():
            op_stat["avg_time"] = op_stat["total_time"] / op_stat["count"]
        
        return {
            "total_playlists": len(self.playlists),
            "total_execution_time": round(total_time, 6),
            "total_comparisons_made": total_comparisons,
            "total_duplicates_found": total_duplicates,
            "similarity_threshold": self.similarity_threshold,
            "current_memory_usage_mb": self._estimate_memory_usage(),
            "operation_breakdown": operation_stats,
            "efficiency_metrics": {
                "avg_comparison_time": round(total_time / max(total_comparisons, 1), 6),
                "duplicates_per_comparison": round(total_duplicates / max(total_comparisons, 1), 4)
            },
            "data_loader_integration": {
                "data_source": self.data_loader.json_file_path,
                "songs_available": len(self.data_loader.get_all_songs()),
                "data_loaded": self.data_loader.is_loaded(),
                "cache_info": self.data_loader.get_cache_info()
            }
        }
    
    def _estimate_memory_usage(self) -> float:
        """
        Estimate memory usage in MB
        
        Returns:
            Estimated memory usage in megabytes
        """
        # More accurate estimation with Song objects
        playlist_memory = len(self.playlists) * 0.002  # ~2KB per playlist with Song objects
    def _estimate_memory_usage(self) -> float:
        """
        Estimate memory usage in MB
        
        Returns:
            Estimated memory usage in megabytes
        """
        # More accurate estimation with Song objects
        playlist_memory = len(self.playlists) * 0.002  # ~2KB per playlist with Song objects
        hashset_memory = sum(len(s) * 0.0001 for s in self.playlist_sets.values())  # ~100B per Song object reference
        metrics_memory = len(self.performance_metrics) * 0.0001  # ~100B per metric
        
        return round(playlist_memory + hashset_memory + metrics_memory, 4)
    
    def clear_metrics(self) -> None:
        """Clear all performance metrics"""
        self.performance_metrics.clear()
    
    def remove_playlist(self, playlist_id: str) -> bool:
        """
        Remove playlist from the system
        
        Args:
            playlist_id: ID of playlist to remove
            
        Returns:
            True if removed successfully, False if not found
        """
        if playlist_id in self.playlists:
            del self.playlists[playlist_id]
            del self.playlist_sets[playlist_id]
            print(f"🗑️  Removed playlist '{playlist_id}'")
            return True
        return False


# Integration utility functions
def create_duplicate_detector_with_data(json_file_path: str = "data/sample_song.json", 
                                       similarity_threshold: float = 0.8) -> DuplicatePlaylistDetector:
    """
    Factory function to create duplicate detector with specific data file
    
    Args:
        json_file_path: Path to JSON song data file
        similarity_threshold: Similarity threshold for duplicate detection
        
    Returns:
        DuplicatePlaylistDetector: Configured duplicate detector
    """
    from backend.models.data_loader import DataLoader
    data_loader = DataLoader(json_file_path)
    data_loader.load_data()  # Force load
    return DuplicatePlaylistDetector(similarity_threshold, data_loader)
    


def demo_integrated_duplicate_detection():
    """
    Demo function showing DataLoader integration
    """
    print("=== PlayWise Integrated Duplicate Playlist Detection Demo ===\n")
    
    try:
        # Initialize duplicate detector with DataLoader
        detector = DuplicatePlaylistDetector(similarity_threshold=0.8)
        
        # Get data source info
        data_stats = detector.data_loader.get_stats()
        if data_stats:
            print(f"📊 Data Source Information:")
            print(f"   File: {data_stats.data_source}")
            print(f"   Total Songs: {data_stats.total_songs}")
            print(f"   Unique Artists: {data_stats.unique_artists}")
            print(f"   Average Rating: {data_stats.avg_rating}")
            print()
        
        # Create sample playlists from DataLoader
        print("📝 Creating Sample Playlists from DataLoader:")
        created_playlists = detector.create_sample_playlists_from_dataloader(5)
        
        if not created_playlists:
            print("❌ No playlists created. Cannot demonstrate duplicate detection.")
            return None
        
        print(f"   Created {len(created_playlists)} playlists:")
        for pid in created_playlists:
            playlist = detector.playlists[pid]
            print(f"      '{playlist.name}': {len(playlist.songs)} songs")
        print()
        
        # Create some intentionally similar playlists for demonstration
        print("🔄 Creating Similar Playlists for Demo:")
        songs = detector.data_loader.get_all_songs()
        
        if len(songs) >= 10:
            # Create two playlists with significant overlap
            high_rated_songs = [s for s in songs if s.rating >= 4.0][:15]
            similar_songs = high_rated_songs[:12] + [s for s in songs if s not in high_rated_songs][:3]
            
            detector.add_playlist_from_song_ids(
                "demo_original", 
                "Best Classical Hits",
                [song.id for song in high_rated_songs]
            )
            
            detector.add_playlist_from_song_ids(
                "demo_similar",
                "Top Classical Collection", 
                [song.id for song in similar_songs]
            )
            
            print("   Created 'Best Classical Hits' and 'Top Classical Collection' with overlap")
            print()
        
        # Find all duplicates
        print("🔍 Finding Duplicate Playlists:")
        duplicates = detector.find_all_duplicates()
        
        if duplicates:
            print(f"\n   Found {len(duplicates)} duplicate pairs:")
            for dup in duplicates:
                p1_name = detector.playlists[dup.playlist1_id].name
                p2_name = detector.playlists[dup.playlist2_id].name
                print(f"      '{p1_name}' ↔ '{p2_name}': {dup.similarity_percentage}% similar")
                print(f"         Common songs: {len(dup.common_songs)}")
                print(f"         Common artists: {len(dup.common_artists)}")
                print(f"         Merge recommended: {dup.merge_recommended}")
                print()
                
                # Show merge suggestion for first duplicate
                if duplicates.index(dup) == 0:
                    print("💡 Merge Suggestion:")
                    suggestion = detector.suggest_merge(dup.playlist1_id, dup.playlist2_id)
                    merged = suggestion["merged_playlist"]
                    print(f"      Suggested name: {merged['suggested_name']}")
                    print(f"      Total songs: {merged['total_songs']}")
                    print(f"      Duration: {merged['total_duration_minutes']} minutes")
                    print(f"      Average rating: {merged['average_rating']}★")
                    print(f"      New songs added: {merged['new_songs_added']}")
                    print()
        else:
            print("   No duplicate playlists found")
            print()
        
        # Show similarity matrix for small number of playlists
        if len(detector.playlists) <= 6:
            print("📊 Similarity Matrix:")
            matrix = detector.get_similarity_matrix()
            
            # Print header
            playlist_names = {pid: detector.playlists[pid].name[:15] for pid in matrix.keys()}
            print("    " + "".join(f"{name[:8]:>10}" for name in playlist_names.values()))
            
            # Print matrix rows
            for pid1, similarities in matrix.items():
                row = f"{playlist_names[pid1][:8]:>4} "
                for pid2 in similarities:
                    similarity = similarities[pid2]
                    if similarity >= 0.8:
                        row += f"{'🔥' + str(int(similarity*100)):>9}"
                    elif similarity >= 0.5:
                        row += f"{'⚠️' + str(int(similarity*100)):>9}"
                    else:
                        row += f"{int(similarity*100):>9}"
                print(row)
            print()
        
        # Performance summary
        print("📈 Performance Summary:")
        summary = detector.get_performance_summary()
        print(f"   Total Playlists: {summary['total_playlists']}")
        print(f"   Total Comparisons: {summary['total_comparisons_made']}")
        print(f"   Total Execution Time: {summary['total_execution_time']:.6f}s")
        print(f"   Duplicates Found: {summary['total_duplicates_found']}")
        print(f"   Memory Usage: {summary['current_memory_usage_mb']:.4f} MB")
        print(f"   Data Source: {summary['data_loader_integration']['data_source']}")
        print(f"   Songs Available: {summary['data_loader_integration']['songs_available']}")
        
        return detector
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("   Make sure your JSON file is available and properly formatted")
        return None


# Example usage and integration functions
if __name__ == "__main__":
    demo_integrated_duplicate_detection()