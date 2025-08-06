"""
PlayWise - Integrated Multi-Criteria Sorting Engine
Advanced sorting system with DataLoader integration and performance optimization

Features:
- DataLoader integration for real 100-song dataset
- QuickSort for string-based sorting (title, artist)
- MergeSort for numeric sorting (duration, rating, plays)
- Multi-criteria sorting with primary/secondary keys
- Ascending/descending toggle for each criteria
- Performance benchmarking and comparison
- Strategy pattern for algorithm selection
- Integration-friendly design for playlist management
"""

import time
import random
from typing import List, Callable, Tuple, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod

# Import unified Song class and DataLoader

from backend.models.song import Song
from backend.models.data_loader import get_data_loader


class SortDirection(Enum):
    """Sort direction enumeration"""
    ASCENDING = "asc"
    DESCENDING = "desc"


class SortCriteria(Enum):
    """Available sorting criteria"""
    TITLE = "title"
    ARTIST = "artist"
    DURATION = "duration"
    RATING = "rating"
    PLAYS = "plays"
    DATE_ADDED = "added_timestamp"  # Updated to match unified Song class
    RELEASE_YEAR = "release_year"
    ALBUM = "album"


@dataclass
class SortConfig:
    """
    Configuration for sorting operations
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    criteria: SortCriteria
    direction: SortDirection = SortDirection.ASCENDING
    secondary_criteria: Optional[SortCriteria] = None
    secondary_direction: Optional[SortDirection] = None
    algorithm: str = "auto"  # "quick", "merge", "heap", "auto"


@dataclass
class SortPerformanceMetrics:
    """
    Performance metrics for sorting operations
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    algorithm_used: str
    execution_time: float
    comparisons: int
    swaps: int
    input_size: int
    is_stable: bool
    memory_usage: int  # Additional space used in bytes
    data_source: str  # Added for DataLoader integration
    
    @property
    def comparisons_per_item(self) -> float:
        """Get comparisons per item"""
        return self.comparisons / self.input_size if self.input_size > 0 else 0
    
    @property
    def theoretical_complexity(self) -> str:
        """Get theoretical time complexity for the algorithm"""
        complexity_map = {
            "quicksort": "O(n log n) avg, O(n²) worst",
            "mergesort": "O(n log n) guaranteed",
            "heapsort": "O(n log n) guaranteed",
            "bubblesort": "O(n²)",
            "insertionsort": "O(n²)"
        }
        return complexity_map.get(self.algorithm_used.lower(), "Unknown")


class SortingAlgorithm(ABC):
    """
    Abstract base class for sorting algorithms
    Implements strategy pattern for algorithm selection
    """
    
    def __init__(self):
        self.comparisons = 0
        self.swaps = 0
        self.start_time = 0
        self.is_stable = True
    
    @abstractmethod
    def sort(self, arr: List[Any], comparator: Callable[[Any, Any], int]) -> List[Any]:
        """
        Sort array using specific algorithm
        
        Args:
            arr: Array to sort
            comparator: Comparison function returning -1, 0, or 1
        
        Returns:
            Sorted array
        """
        pass
    
    def reset_metrics(self):
        """Reset performance tracking metrics"""
        self.comparisons = 0
        self.swaps = 0
        self.start_time = time.perf_counter()
    
    def get_metrics(self, algorithm_name: str, input_size: int, data_source: str = "DataLoader") -> SortPerformanceMetrics:
        """Get performance metrics for this sorting operation"""
        execution_time = time.perf_counter() - self.start_time
        return SortPerformanceMetrics(
            algorithm_used=algorithm_name,
            execution_time=execution_time,
            comparisons=self.comparisons,
            swaps=self.swaps,
            input_size=input_size,
            is_stable=self.is_stable,
            memory_usage=0,  # Will be calculated by specific algorithms
            data_source=data_source
        )


class QuickSort(SortingAlgorithm):
    """
    QuickSort implementation optimized for string-based sorting
    
    Time Complexity: O(n log n) average, O(n²) worst case
    Space Complexity: O(log n) average (recursion stack)
    """
    
    def __init__(self):
        super().__init__()
        self.is_stable = False
        self.insertion_threshold = 10
    
    def sort(self, arr: List[Any], comparator: Callable[[Any, Any], int]) -> List[Any]:
        """Sort array using QuickSort algorithm"""
        if not arr:
            return arr
        
        self.reset_metrics()
        result = arr.copy()  # Don't modify original
        self._quicksort(result, 0, len(result) - 1, comparator)
        return result
    
    def _quicksort(self, arr: List[Any], low: int, high: int, comparator: Callable[[Any, Any], int]):
        """Recursive quicksort implementation with optimizations"""
        if low < high:
            # Use insertion sort for small subarrays
            if high - low + 1 <= self.insertion_threshold:
                self._insertion_sort(arr, low, high, comparator)
                return
            
            # Randomized pivot selection
            pivot_idx = random.randint(low, high)
            arr[low], arr[pivot_idx] = arr[pivot_idx], arr[low]
            self.swaps += 1
            
            # 3-way partitioning for handling duplicates efficiently
            lt, gt = self._three_way_partition(arr, low, high, comparator)
            
            # Recursively sort partitions
            self._quicksort(arr, low, lt - 1, comparator)
            self._quicksort(arr, gt + 1, high, comparator)
    
    def _three_way_partition(self, arr: List[Any], low: int, high: int, comparator: Callable[[Any, Any], int]) -> Tuple[int, int]:
        """3-way partitioning: elements < pivot, = pivot, > pivot"""
        pivot = arr[low]
        lt = low
        i = low + 1
        gt = high + 1
        
        while i < gt:
            self.comparisons += 1
            cmp_result = comparator(arr[i], pivot)
            
            if cmp_result < 0:
                arr[lt], arr[i] = arr[i], arr[lt]
                self.swaps += 1
                lt += 1
                i += 1
            elif cmp_result > 0:
                gt -= 1
                arr[i], arr[gt] = arr[gt], arr[i]
                self.swaps += 1
            else:
                i += 1
        
        return lt, gt
    
    def _insertion_sort(self, arr: List[Any], low: int, high: int, comparator: Callable[[Any, Any], int]):
        """Insertion sort for small subarrays"""
        for i in range(low + 1, high + 1):
            key = arr[i]
            j = i - 1
            
            while j >= low:
                self.comparisons += 1
                if comparator(arr[j], key) <= 0:
                    break
                arr[j + 1] = arr[j]
                self.swaps += 1
                j -= 1
            
            arr[j + 1] = key
            if j + 1 != i:
                self.swaps += 1


class MergeSort(SortingAlgorithm):
    """
    MergeSort implementation optimized for numeric sorting
    
    Time Complexity: O(n log n) guaranteed
    Space Complexity: O(n) for auxiliary array
    """
    
    def __init__(self):
        super().__init__()
        self.is_stable = True
        self.auxiliary_space = 0
    
    def sort(self, arr: List[Any], comparator: Callable[[Any, Any], int]) -> List[Any]:
        """Sort array using MergeSort algorithm"""
        if not arr:
            return arr
        
        self.reset_metrics()
        result = arr.copy()
        self.auxiliary_space = len(result)
        aux = [None] * len(result)
        self._mergesort(result, aux, 0, len(result) - 1, comparator)
        return result
    
    def _mergesort(self, arr: List[Any], aux: List[Any], low: int, high: int, comparator: Callable[[Any, Any], int]):
        """Recursive mergesort implementation"""
        if low >= high:
            return
        
        mid = low + (high - low) // 2
        
        self._mergesort(arr, aux, low, mid, comparator)
        self._mergesort(arr, aux, mid + 1, high, comparator)
        
        # Optimization: if already sorted, skip merge
        self.comparisons += 1
        if comparator(arr[mid], arr[mid + 1]) <= 0:
            return
        
        self._merge(arr, aux, low, mid, high, comparator)
    
    def _merge(self, arr: List[Any], aux: List[Any], low: int, mid: int, high: int, comparator: Callable[[Any, Any], int]):
        """Merge two sorted subarrays"""
        # Copy to auxiliary array
        for k in range(low, high + 1):
            aux[k] = arr[k]
        
        i = low
        j = mid + 1
        k = low
        
        # Merge back to original array
        while i <= mid and j <= high:
            self.comparisons += 1
            if comparator(aux[i], aux[j]) <= 0:
                arr[k] = aux[i]
                i += 1
            else:
                arr[k] = aux[j]
                j += 1
            k += 1
            self.swaps += 1
        
        # Copy remaining elements
        while i <= mid:
            arr[k] = aux[i]
            i += 1
            k += 1
            self.swaps += 1
        
        while j <= high:
            arr[k] = aux[j]
            j += 1
            k += 1
            self.swaps += 1
    
    def get_metrics(self, algorithm_name: str, input_size: int, data_source: str = "DataLoader") -> SortPerformanceMetrics:
        """Get performance metrics including memory usage"""
        metrics = super().get_metrics(algorithm_name, input_size, data_source)
        metrics.memory_usage = self.auxiliary_space * 8  # Assuming 8 bytes per reference
        return metrics


class HeapSort(SortingAlgorithm):
    """
    HeapSort implementation for guaranteed O(n log n) performance
    
    Time Complexity: O(n log n) guaranteed
    Space Complexity: O(1) in-place sorting
    """
    
    def __init__(self):
        super().__init__()
        self.is_stable = False
    
    def sort(self, arr: List[Any], comparator: Callable[[Any, Any], int]) -> List[Any]:
        """Sort array using HeapSort algorithm"""
        if not arr:
            return arr
        
        self.reset_metrics()
        result = arr.copy()
        n = len(result)
        
        # Build max heap
        for i in range(n // 2 - 1, -1, -1):
            self._heapify(result, n, i, comparator)
        
        # Extract elements from heap one by one
        for i in range(n - 1, 0, -1):
            result[0], result[i] = result[i], result[0]
            self.swaps += 1
            self._heapify(result, i, 0, comparator)
        
        return result
    
    def _heapify(self, arr: List[Any], n: int, i: int, comparator: Callable[[Any, Any], int]):
        """Heapify a subtree rooted at index i"""
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2
        
        if left < n:
            self.comparisons += 1
            if comparator(arr[left], arr[largest]) > 0:
                largest = left
        
        if right < n:
            self.comparisons += 1
            if comparator(arr[right], arr[largest]) > 0:
                largest = right
        
        if largest != i:
            arr[i], arr[largest] = arr[largest], arr[i]
            self.swaps += 1
            self._heapify(arr, n, largest, comparator)


class MultiCriteriaSortingEngine:
    """
    Advanced sorting engine with DataLoader integration and multi-criteria support
    
    Features:
    - DataLoader integration for real song data
    - Multiple sorting algorithms with automatic selection
    - Multi-criteria sorting with primary/secondary keys
    - Performance benchmarking and comparison
    - Integration-friendly design for playlist management
    """
    
    def __init__(self, data_loader=None):
        """
        Initialize sorting engine with DataLoader integration
        
        Args:
            data_loader: DataLoader instance (optional, will use singleton if None)
        """
        # Get DataLoader instance
        self.data_loader = data_loader or get_data_loader()
        
        # Algorithm registry
        self.algorithms = {
            "quicksort": QuickSort(),
            "mergesort": MergeSort(),
            "heapsort": HeapSort()
        }
        
        # Performance tracking
        self.sort_history = []
        self.total_sorts = 0
        self.total_items_sorted = 0
        
        # Algorithm selection thresholds
        self.algorithm_thresholds = {
            "small_array": 50,
            "medium_array": 1000,
            "large_array": 10000
        }
        
        # Comparator cache for efficiency
        self._comparator_cache = {}
        
        print(f"🔄 Sorting engine initialized with DataLoader")
        print(f"   Data source: {self.data_loader.json_file_path}")
        print(f"   Available algorithms: {list(self.algorithms.keys())}")
    
    def sort_songs(self, songs: List[Song] = None, config: SortConfig = None) -> Tuple[List[Song], SortPerformanceMetrics]:
        """
        Sort songs based on configuration with performance tracking
        
        Args:
            songs: List of Song objects to sort (if None, uses all songs from DataLoader)
            config: Sorting configuration (if None, uses default title sorting)
        
        Returns:
            Tuple[List[Song], SortPerformanceMetrics]: Sorted songs and metrics
        """
        # Use DataLoader songs if none provided
        if songs is None:
            songs = self.data_loader.get_all_songs()
            print(f"📊 Sorting {len(songs)} songs from DataLoader")
        
        # Use default config if none provided
        if config is None:
            config = SortConfig(SortCriteria.TITLE, SortDirection.ASCENDING)
        
        if not songs:
            return [], SortPerformanceMetrics("none", 0, 0, 0, 0, True, 0, "empty")
        
        # Select optimal algorithm
        algorithm_name = self._select_algorithm(len(songs), config)
        algorithm = self.algorithms[algorithm_name]
        
        # Create multi-criteria comparator
        comparator = self._create_comparator(config)
        
        # Perform sorting
        start_time = time.perf_counter()
        sorted_songs = algorithm.sort(songs, comparator)
        
        # Get performance metrics
        data_source = f"DataLoader ({self.data_loader.json_file_path})"
        metrics = algorithm.get_metrics(algorithm_name, len(songs), data_source)
        
        # Update tracking
        self.sort_history.append(metrics)
        self.total_sorts += 1
        self.total_items_sorted += len(songs)
        
        print(f"✅ Sorted {len(songs)} songs using {algorithm_name} in {metrics.execution_time:.6f}s")
        print(f"   Comparisons: {metrics.comparisons}, Swaps: {metrics.swaps}")
        
        return sorted_songs, metrics
    
    def _select_algorithm(self, size: int, config: SortConfig) -> str:
        """Select optimal sorting algorithm based on input characteristics"""
        if config.algorithm != "auto":
            return config.algorithm.lower().replace("sort", "sort")
        
        # For small arrays, quicksort with insertion sort hybrid is fastest
        if size <= self.algorithm_thresholds["small_array"]:
            return "quicksort"
        
        # For string-based sorting, quicksort is typically faster due to cache locality
        if config.criteria in [SortCriteria.TITLE, SortCriteria.ARTIST, SortCriteria.ALBUM]:
            return "quicksort"
        
        # For numeric sorting where stability matters, use mergesort
        if config.secondary_criteria is not None:
            return "mergesort"  # Stable sort preserves secondary order
        
        # For large arrays, consider mergesort for guaranteed performance
        if size >= self.algorithm_thresholds["large_array"]:
            return "mergesort"
        
        # Default to quicksort for general use
        return "quicksort"
    
    def _create_comparator(self, config: SortConfig) -> Callable[[Song, Song], int]:
        """Create multi-criteria comparison function"""
        # Check cache first
        cache_key = (config.criteria, config.direction, config.secondary_criteria, config.secondary_direction)
        if cache_key in self._comparator_cache:
            return self._comparator_cache[cache_key]
        
        def multi_criteria_comparator(song1: Song, song2: Song) -> int:
            """Multi-criteria comparison function"""
            # Primary comparison
            primary_result = self._compare_by_criteria(song1, song2, config.criteria)
            
            # Apply direction
            if config.direction == SortDirection.DESCENDING:
                primary_result = -primary_result
            
            # If primary comparison is tie and we have secondary criteria
            if primary_result == 0 and config.secondary_criteria:
                secondary_result = self._compare_by_criteria(song1, song2, config.secondary_criteria)
                
                # Apply secondary direction
                if config.secondary_direction == SortDirection.DESCENDING:
                    secondary_result = -secondary_result
                
                return secondary_result
            
            return primary_result
        
        # Cache the comparator
        self._comparator_cache[cache_key] = multi_criteria_comparator
        return multi_criteria_comparator
    
    def _compare_by_criteria(self, song1: Song, song2: Song, criteria: SortCriteria) -> int:
        """Compare two songs by specific criteria"""
        if criteria == SortCriteria.TITLE:
            return self._string_compare(song1.title.lower(), song2.title.lower())
        elif criteria == SortCriteria.ARTIST:
            return self._string_compare(song1.artist.lower(), song2.artist.lower())
        elif criteria == SortCriteria.DURATION:
            return self._numeric_compare(song1.duration, song2.duration)
        elif criteria == SortCriteria.RATING:
            return self._numeric_compare(song1.rating, song2.rating)
        elif criteria == SortCriteria.PLAYS:
            return self._numeric_compare(song1.plays, song2.plays)
        elif criteria == SortCriteria.RELEASE_YEAR:
            return self._numeric_compare(song1.release_year, song2.release_year)
        elif criteria == SortCriteria.ALBUM:
            return self._string_compare(song1.album.lower(), song2.album.lower())
        elif criteria == SortCriteria.DATE_ADDED:
            # Convert ISO timestamp to comparable format
            date1 = datetime.fromisoformat(song1.added_timestamp.replace('Z', '+00:00'))
            date2 = datetime.fromisoformat(song2.added_timestamp.replace('Z', '+00:00'))
            return self._numeric_compare(date1.timestamp(), date2.timestamp())
        else:
            return 0
    
    def _string_compare(self, s1: str, s2: str) -> int:
        """String comparison function"""
        if s1 < s2:
            return -1
        elif s1 > s2:
            return 1
        else:
            return 0
    
    def _numeric_compare(self, n1: float, n2: float) -> int:
        """Numeric comparison function"""
        if n1 < n2:
            return -1
        elif n1 > n2:
            return 1
        else:
            return 0
    
    def sort_by_criteria(self, criteria: str, ascending: bool = True, secondary: str = None) -> Tuple[List[Song], SortPerformanceMetrics]:
        """
        Convenience method for sorting by criteria string
        
        Args:
            criteria: Primary sorting criteria
            ascending: Sort direction
            secondary: Optional secondary criteria
        
        Returns:
            Tuple[List[Song], SortPerformanceMetrics]: Sorted songs and metrics
        """
        config = SortConfig(
            criteria=SortCriteria(criteria),
            direction=SortDirection.ASCENDING if ascending else SortDirection.DESCENDING,
            secondary_criteria=SortCriteria(secondary) if secondary else None,
            secondary_direction=SortDirection.ASCENDING if secondary else None
        )
        
        return self.sort_songs(config=config)
    
    def get_sorted_playlist_suggestions(self) -> Dict[str, List[Song]]:
        """
        Get various sorted playlists as suggestions
        
        Returns:
            Dict[str, List[Song]]: Dictionary of suggested sorted playlists
        """
        suggestions = {}
        
        try:
            # Most popular songs
            popular_songs, _ = self.sort_by_criteria("plays", ascending=False)
            suggestions["Most Popular"] = popular_songs[:20]
            
            # Highest rated songs
            top_rated, _ = self.sort_by_criteria("rating", ascending=False)
            suggestions["Top Rated"] = top_rated[:20]
            
            # Recently added
            recent, _ = self.sort_by_criteria("added_timestamp", ascending=False)
            suggestions["Recently Added"] = recent[:20]
            
            # Alphabetical by title
            alphabetical, _ = self.sort_by_criteria("title", ascending=True)
            suggestions["Alphabetical"] = alphabetical[:20]
            
            # Longest songs
            longest, _ = self.sort_by_criteria("duration", ascending=False)
            suggestions["Longest Songs"] = longest[:20]
            
        except Exception as e:
            print(f"⚠️  Error generating playlist suggestions: {e}")
        
        return suggestions
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        if not self.sort_history:
            return {
                "total_sorts": 0,
                "total_items_sorted": 0,
                "data_source": self.data_loader.json_file_path,
                "data_loader_stats": self.data_loader.get_stats().__dict__ if self.data_loader.get_stats() else None
            }
        
        # Calculate statistics
        total_time = sum(metrics.execution_time for metrics in self.sort_history)
        avg_time = total_time / len(self.sort_history)
        
        # Algorithm usage statistics
        algorithm_usage = {}
        for metrics in self.sort_history:
            algorithm_usage[metrics.algorithm_used] = algorithm_usage.get(metrics.algorithm_used, 0) + 1
        
        # Performance trends
        recent_sorts = self.sort_history[-10:] if len(self.sort_history) >= 10 else self.sort_history
        recent_avg_time = sum(metrics.execution_time for metrics in recent_sorts) / len(recent_sorts)
        
        return {
            "total_sorts": self.total_sorts,
            "total_items_sorted": self.total_items_sorted,
            "average_execution_time": avg_time,
            "recent_average_time": recent_avg_time,
            "algorithm_usage": algorithm_usage,
            "most_used_algorithm": max(algorithm_usage.items(), key=lambda x: x[1])[0] if algorithm_usage else None,
            "performance_improvement": (avg_time - recent_avg_time) / avg_time * 100 if avg_time > 0 else 0,
            "cache_hit_rate": len(self._comparator_cache) / max(self.total_sorts, 1) * 100,
            "data_source": self.data_loader.json_file_path,
            "data_loader_integration": {
                "songs_available": len(self.data_loader.get_all_songs()),
                "data_loaded": self.data_loader.is_loaded(),
                "cache_info": self.data_loader.get_cache_info()
            }
        }
    
    def clear_cache(self):
        """Clear comparator cache to free memory"""
        self._comparator_cache.clear()
    
    def reset_metrics(self):
        """Reset all performance tracking"""
        self.sort_history.clear()
        self.total_sorts = 0
        self.total_items_sorted = 0
        self.clear_cache()


# Integration-friendly factory functions
def create_sort_config(criteria: str, direction: str = "asc", secondary_criteria: str = None, 
                      secondary_direction: str = None, algorithm: str = "auto") -> SortConfig:
    """
    Factory function to create SortConfig from strings
    
    Args:
        criteria: Primary sorting criteria
        direction: Sort direction ("asc" or "desc")
        secondary_criteria: Secondary sorting criteria (optional)
        secondary_direction: Secondary sort direction (optional)
        algorithm: Algorithm preference ("auto", "quick", "merge", "heap")
    
    Returns:
        SortConfig: Configuration object
    """
    return SortConfig(
        criteria=SortCriteria(criteria),
        direction=SortDirection(direction),
        secondary_criteria=SortCriteria(secondary_criteria) if secondary_criteria else None,
        secondary_direction=SortDirection(secondary_direction) if secondary_direction else None,
        algorithm=algorithm
    )


def quick_sort_songs(songs: List[Song] = None, by: str = "title", descending: bool = False) -> List[Song]:
    """
    Quick utility function for simple song sorting
    
    Args:
        songs: List of songs to sort (if None, uses DataLoader)
        by: Sorting criteria ("title", "artist", "duration", etc.)
        descending: Whether to sort in descending order
    
    Returns:
        List[Song]: Sorted songs
    """
    engine = MultiCriteriaSortingEngine()
    config = create_sort_config(by, "desc" if descending else "asc", algorithm="quicksort")
    sorted_songs, _ = engine.sort_songs(songs, config)
    return sorted_songs


# Integration utility functions
def create_sorting_engine_with_data(json_file_path: str = "data/sample_songs.json") -> MultiCriteriaSortingEngine:
    """
    Factory function to create sorting engine with specific data file
    
    Args:
        json_file_path: Path to JSON song data file
        
    Returns:
        MultiCriteriaSortingEngine: Configured sorting engine
    """
    from backend.models.data_loader import DataLoader
    data_loader = DataLoader(json_file_path)
    data_loader.load_data()  # Force load
    return MultiCriteriaSortingEngine(data_loader)


def demo_integrated_sorting_engine():
    """
    Demo function showing DataLoader integration
    """
    print("=== PlayWise Integrated Multi-Criteria Sorting Engine Demo ===\n")
    
    try:
        # Initialize sorting engine with DataLoader
        engine = MultiCriteriaSortingEngine()
        
        # Get data source info
        data_stats = engine.data_loader.get_stats()
        if data_stats:
            print(f"📊 Data Source Information:")
            print(f"   File: {data_stats.data_source}")
            print(f"   Total Songs: {data_stats.total_songs}")
            print(f"   Unique Artists: {data_stats.unique_artists}")
            print(f"   Average Rating: {data_stats.avg_rating}")
            print(f"   Total Duration: {data_stats.total_duration_minutes} minutes")
            print()
        
        # Demo various sorting operations
        print("🔄 Sorting Examples:")
        
        # 1. Sort by title (alphabetical)
        print("1. Sorting by Title (Alphabetical):")
        config = create_sort_config("title", "asc", algorithm="quicksort")
        sorted_by_title, metrics = engine.sort_songs(config=config)
        
        for song in sorted_by_title[:5]:
            print(f"   {song}")
        print(f"   Performance: {metrics.algorithm_used} - {metrics.execution_time:.6f}s")
        print()
        
        # 2. Sort by rating (highest first)
        print("2. Sorting by Rating (Highest First):")
        sorted_by_rating, metrics = engine.sort_by_criteria("rating", ascending=False)
        
        for song in sorted_by_rating[:5]:
            print(f"   {song} - {song.rating}★")
        print(f"   Performance: {metrics.algorithm_used} - {metrics.execution_time:.6f}s")
        print()
        
        # 3. Multi-criteria sorting (by artist, then by title)
        print("3. Multi-Criteria Sorting (Artist, then Title):")
        config = create_sort_config("artist", "asc", "title", "asc", "mergesort")
        sorted_multi, metrics = engine.sort_songs(config=config)
        
        for song in sorted_multi[:5]:
            print(f"   {song}")
        print(f"   Performance: {metrics.algorithm_used} - {metrics.execution_time:.6f}s")
        print()
        
        # 4. Sort by duration (longest first)
        print("4. Sorting by Duration (Longest First):")
        sorted_by_duration, metrics = engine.sort_by_criteria("duration", ascending=False)
        
        for song in sorted_by_duration[:5]:
            minutes = song.duration // 60
            seconds = song.duration % 60
            print(f"   {song} - {minutes}:{seconds:02d}")
        print(f"   Performance: {metrics.algorithm_used} - {metrics.execution_time:.6f}s")
        print()
        
        # 5. Playlist suggestions
        print("5. Playlist Suggestions:")
        suggestions = engine.get_sorted_playlist_suggestions()
        
        for playlist_name, songs in suggestions.items():
            if songs:  # Only show if we have songs
                print(f"   {playlist_name}: {len(songs)} songs")
                if songs:
                    print(f"      Top song: {songs[0]}")
        print()
        
        # 6. Performance summary
        print("6. Performance Summary:")
        summary = engine.get_performance_summary()
        print(f"   Total Sorts Performed: {summary['total_sorts']}")
        print(f"   Total Items Sorted: {summary['total_items_sorted']}")
        print(f"   Average Execution Time: {summary['average_execution_time']:.6f}s")
        if summary['most_used_algorithm']:
            print(f"   Most Used Algorithm: {summary['most_used_algorithm']}")
        print(f"   Data Source: {summary['data_source']}")
        print(f"   Songs Available: {summary['data_loader_integration']['songs_available']}")
        
        return engine
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        print("   Make sure your JSON file is available and properly formatted")
        return None


# Example usage and testing functions
if __name__ == "__main__":
    demo_integrated_sorting_engine()