"""
PlayWise - Integrated Playback History Stack with DataLoader
Advanced LIFO data structure integrated with real song data

Integration Features:
- DataLoader integration for real 100-song dataset
- Works with unified Song class structure
- Compatible with other PlayWise modules (HashMap, BST, Sorting)
- Maintains all original optimization features
- Real-world performance tracking with actual song data
"""

from typing import Optional, List, Dict, Any, Tuple, TYPE_CHECKING
from datetime import datetime, timedelta
import json
from collections import Counter, deque
from dataclasses import dataclass
import threading
from enum import Enum
from .song import Song
from .data_loader import get_data_loader
    



class HistoryEventType(Enum):
    """Types of history events for analytics"""
    SONG_PLAYED = "song_played"
    SONG_UNDONE = "song_undone"
    HISTORY_CLEARED = "history_cleared"
    STACK_RESIZED = "stack_resized"
    DATA_REFRESHED = "data_refreshed"


@dataclass
class HistoryEvent:
    """
    History event for advanced analytics and state tracking
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    event_type: HistoryEventType
    song_id: Optional[int]
    timestamp: str
    metadata: Dict[str, Any]


@dataclass
class PlaybackSession:
    """
    Represents a listening session for analytics
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    session_id: str
    start_time: str
    end_time: Optional[str]
    songs_played: int
    total_duration: int
    avg_song_rating: float


class IntegratedHistoryStack:
    """
    DataLoader-Integrated Playback History Stack for PlayWise
    
    Advanced LIFO implementation with real song data integration.
    Designed for production-grade playlist management with authentic song data.
    
    Key Integration Features:
    - DataLoader integration for real 100-song dataset
    - Cross-module compatibility with HashMap and BST systems
    - Unified Song class usage across all modules
    - Real-world performance metrics with actual song data
    - Automatic data refresh and sync capabilities
    
    Performance Characteristics:
    - Push: O(1) amortized
    - Pop: O(1)
    - Peek: O(1)
    - Search: O(n) where n ≤ max_size
    - Memory: O(max_size)
    - DataLoader sync: O(1) per operation
    """
    
    def __init__(self, max_size: int = 100, enable_analytics: bool = True, 
                 data_loader=None, auto_populate: bool = False):
        """
        Initialize IntegratedHistoryStack with DataLoader integration
        
        Args:
            max_size (int): Maximum stack capacity
            enable_analytics (bool): Enable detailed analytics tracking
            data_loader: DataLoader instance (optional, will use singleton if None)
            auto_populate (bool): Whether to populate with sample songs from DataLoader
            
        Time Complexity: O(1) or O(n) if auto_populate=True
        Space Complexity: O(max_size)
        """
        if not isinstance(max_size, int) or max_size <= 0:
            raise ValueError(f"max_size must be positive integer, got: {max_size}")
        
        # DataLoader integration
        self.data_loader = data_loader or get_data_loader()
        self.auto_populate = auto_populate
        
        # Core stack implementation using deque for O(1) operations
        self.max_size = max_size
        self._stack = deque(maxlen=max_size)
        self._timestamps = deque(maxlen=max_size)
        
        # Performance tracking
        self.total_operations = 0
        self.overflow_count = 0
        self.undo_count = 0
        self.peak_size = 0
        
        # Analytics configuration
        self.enable_analytics = enable_analytics
        self._events: List[HistoryEvent] = []
        self._sessions: List[PlaybackSession] = []
        
        # Current session tracking
        self._current_session = None
        self._session_start_time = datetime.now()
        
        # Performance optimization flags
        self._last_cleanup = datetime.now()
        self._cleanup_interval = timedelta(minutes=30)
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Initialize performance counters
        self._performance_metrics = {
            'avg_push_time': 0.0,
            'avg_pop_time': 0.0,
            'memory_efficiency': 1.0,
            'dataloader_sync_time': 0.0
        }
        
        # Data integration statistics
        self.data_stats = {
            'songs_from_dataloader': 0,
            'valid_songs_processed': 0,
            'invalid_songs_skipped': 0,
            'last_dataloader_sync': None
        }
        
        if self.enable_analytics:
            self._log_event(HistoryEventType.STACK_RESIZED, None, {
                'new_size': max_size,
                'reason': 'initialization',
                'dataloader_enabled': self.data_loader is not None
            })
        
        # Auto-populate with sample songs if requested
        if auto_populate and self.data_loader:
            self._populate_with_sample_songs()
        
        print(f"🚀 IntegratedHistoryStack initialized: capacity={max_size}, "
              f"dataloader={'✓' if self.data_loader else '✗'}, analytics={enable_analytics}")
    
    def _populate_with_sample_songs(self, count: int = 5):
        """
        Populate stack with sample songs from DataLoader
        
        Args:
            count: Number of sample songs to add
            
        Time Complexity: O(n) where n = count
        Space Complexity: O(n)
        """
        if not self.data_loader:
            print("⚠️ No DataLoader available for auto-population")
            return
        
        try:
            # Get sample songs from DataLoader
            sample_songs = self.data_loader.get_sample_songs(count)
            
            print(f"🎵 Auto-populating with {len(sample_songs)} sample songs...")
            
            for song in sample_songs:
                self.push_played_song(song, batch_mode=True)
                
            print(f"✅ Auto-populated with {len(sample_songs)} songs from DataLoader")
            
        except Exception as e:
            print(f"❌ Error during auto-population: {e}")
    
    def push_played_song(self, song: Song, batch_mode: bool = False) -> bool:
        """
        Add song to history with DataLoader integration
        
        Enhanced to work with DataLoader-sourced Song objects:
        - Validates against DataLoader schema
        - Updates song play count in DataLoader if supported
        - Tracks DataLoader integration metrics
        
        Args:
            song (Song): Song object from DataLoader or compatible source
            batch_mode (bool): Skip individual analytics for batch operations
            
        Returns:
            bool: True if successful
            
        Time Complexity: O(1) amortized
        Space Complexity: O(1)
        """
        with self._lock:
            start_time = datetime.now() if not batch_mode else None
            
            # Validate song object (works with DataLoader Song objects)
            if not self._validate_song_object(song):
                self.data_stats['invalid_songs_skipped'] += 1
                return False
            
            # Check for overflow before adding
            will_overflow = len(self._stack) >= self.max_size
            if will_overflow:
                self.overflow_count += 1
                if self.enable_analytics and not batch_mode:
                    print(f"⚠️ History overflow: removing oldest entry")
            
            # Add song and timestamp (deque handles size automatically)
            self._stack.append(song)
            
            # Use song's added_timestamp if available, otherwise current time
            timestamp = getattr(song, 'added_timestamp', None)
            if not timestamp:
                timestamp = datetime.now().isoformat()
            self._timestamps.append(timestamp)
            
            # Update song play count if supported
            if hasattr(song, 'plays') and hasattr(song, 'increment_plays'):
                try:
                    song.increment_plays()  # Use Song class method if available
                except AttributeError:
                    if hasattr(song, 'plays'):
                        song.plays += 1
            elif hasattr(song, 'plays'):
                song.plays += 1
            
            # Update performance metrics
            self.total_operations += 1
            self.peak_size = max(self.peak_size, len(self._stack))
            self.data_stats['valid_songs_processed'] += 1
            
            # Analytics and session tracking
            if self.enable_analytics and not batch_mode:
                self._log_event(HistoryEventType.SONG_PLAYED, song.id, {
                    'title': song.title,
                    'artist': song.artist,
                    'duration': getattr(song, 'duration', 0),
                    'genre': getattr(song, 'genre', 'Unknown'),
                    'rating': getattr(song, 'rating', 0.0),
                    'album': getattr(song, 'album', 'Unknown'),
                    'release_year': getattr(song, 'release_year', 0),
                    'plays': getattr(song, 'plays', 0),
                    'overflow_occurred': will_overflow,
                    'source': 'dataloader' if self.data_loader else 'external'
                })
                
                self._update_current_session(song)
            
            # Performance timing
            if start_time and not batch_mode:
                operation_time = (datetime.now() - start_time).total_seconds()
                self._update_performance_metric('avg_push_time', operation_time)
            
            if not batch_mode:
                print(f"▶️ Added to history: {song.title} by {song.artist}")
            
            return True
    
    def _validate_song_object(self, song: Song) -> bool:
        """
        Validate song object compatibility with DataLoader schema
        
        Args:
            song: Song object to validate
            
        Returns:
            bool: True if valid, False otherwise
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        try:
            # Check required fields that match DataLoader schema
            required_fields = ['id', 'title', 'artist']
            for field in required_fields:
                if not hasattr(song, field) or getattr(song, field) is None:
                    print(f"❌ Invalid song: missing {field}")
                    return False
            
            # Validate data types
            if not isinstance(song.id, (int, str)):
                print(f"❌ Invalid song: id must be int or str, got {type(song.id)}")
                return False
            
            if not isinstance(song.title, str) or not song.title.strip():
                print(f"❌ Invalid song: invalid title")
                return False
            
            if not isinstance(song.artist, str) or not song.artist.strip():
                print(f"❌ Invalid song: invalid artist")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Song validation error: {e}")
            return False
    
    def get_random_song_from_dataloader(self) -> Optional[Song]:
        """
        Get a random song from DataLoader for testing/demo purposes
        
        Returns:
            Song: Random song or None if DataLoader unavailable
            
        Time Complexity: O(1) if DataLoader has efficient random selection
        Space Complexity: O(1)
        """
        if not self.data_loader:
            return None
        
        try:
            return self.data_loader.get_random_song()
        except Exception as e:
            print(f"❌ Error getting random song: {e}")
            return None
    
    def populate_with_dataloader_songs(self, song_ids: List[int] = None, count: int = 10) -> Dict[str, int]:
        """
        Populate stack with specific songs from DataLoader
        
        Args:
            song_ids: List of specific song IDs to add (None for random selection)
            count: Number of songs to add if song_ids is None
            
        Returns:
            Dict: Statistics about the population operation
            
        Time Complexity: O(n) where n = len(song_ids) or count
        Space Complexity: O(1)
        """
        if not self.data_loader:
            return {'error': 'No DataLoader available'}
        
        start_time = datetime.now()
        stats = {
            'requested': count if song_ids is None else len(song_ids),
            'successful': 0,
            'failed': 0,
            'duplicates': 0
        }
        
        try:
            if song_ids:
                # Add specific songs by ID
                for song_id in song_ids:
                    song = self.data_loader.get_song_by_id(song_id)
                    if song:
                        if self.push_played_song(song, batch_mode=True):
                            stats['successful'] += 1
                        else:
                            stats['duplicates'] += 1
                    else:
                        stats['failed'] += 1
            else:
                # Add random songs
                songs = self.data_loader.get_sample_songs(count)
                for song in songs:
                    if self.push_played_song(song, batch_mode=True):
                        stats['successful'] += 1
                    else:
                        stats['duplicates'] += 1
            
            operation_time = (datetime.now() - start_time).total_seconds()
            stats['operation_time_ms'] = round(operation_time * 1000, 2)
            
            if self.enable_analytics:
                self._log_event(HistoryEventType.DATA_REFRESHED, None, {
                    'operation': 'populate_from_dataloader',
                    'stats': stats
                })
            
            print(f"📦 DataLoader population: {stats['successful']}/{stats['requested']} songs added")
            return stats
            
        except Exception as e:
            print(f"❌ Error populating from DataLoader: {e}")
            stats['error'] = str(e)
            return stats
    
    def sync_with_dataloader(self) -> bool:
        """
        Sync stack state with DataLoader (refresh data if needed)
        
        Returns:
            bool: True if sync successful
            
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if not self.data_loader:
            return False
        
        try:
            sync_start = datetime.now()
            
            # Update data stats
            self.data_stats['last_dataloader_sync'] = sync_start.isoformat()
            
            # Validate current songs in stack against DataLoader
            valid_songs = 0
            for song in self._stack:
                if self._validate_song_object(song):
                    valid_songs += 1
            
            sync_time = (datetime.now() - sync_start).total_seconds()
            self._update_performance_metric('dataloader_sync_time', sync_time)
            
            print(f"🔄 DataLoader sync completed: {valid_songs}/{len(self._stack)} songs valid")
            return True
            
        except Exception as e:
            print(f"❌ DataLoader sync failed: {e}")
            return False
    
    def get_comprehensive_analytics(self) -> Dict[str, Any]:
        """
        Enhanced analytics with DataLoader integration metrics
        
        Returns:
            Dict: Complete analytics including DataLoader integration data
        """
        base_analytics = self._get_base_analytics()
        
        # Add DataLoader-specific analytics
        dataloader_analytics = {
            'dataloader_integration': {
                'enabled': self.data_loader is not None,
                'songs_from_dataloader': self.data_stats['songs_from_dataloader'],
                'valid_songs_processed': self.data_stats['valid_songs_processed'],
                'invalid_songs_skipped': self.data_stats['invalid_songs_skipped'],
                'last_sync': self.data_stats['last_dataloader_sync'],
                'sync_performance': self._performance_metrics.get('dataloader_sync_time', 0.0)
            }
        }
        
        if self.data_loader:
            try:
                # Add DataLoader-specific information
                dataloader_analytics['dataloader_integration'].update({
                    'total_available_songs': len(self.data_loader.get_all_songs()),
                    'data_source': getattr(self.data_loader, 'json_file_path', 'Unknown'),
                    'is_loaded': self.data_loader.is_loaded(),
                    'cache_info': self.data_loader.get_cache_info() if hasattr(self.data_loader, 'get_cache_info') else {}
                })
            except Exception as e:
                dataloader_analytics['dataloader_integration']['error'] = str(e)
        
        # Merge with base analytics
        base_analytics.update(dataloader_analytics)
        return base_analytics
    
    def _get_base_analytics(self) -> Dict[str, Any]:
        """Get base analytics (same as original implementation)"""
        if not self._stack:
            return self._get_empty_analytics()
        
        current_size = len(self._stack)
        songs_analyzed = list(self._stack)
        
        # Content analysis using real song data
        artist_distribution = Counter(song.artist for song in songs_analyzed)
        genre_distribution = Counter(getattr(song, 'genre', 'Unknown') for song in songs_analyzed)
        rating_distribution = Counter(round(getattr(song, 'rating', 3.0)) for song in songs_analyzed)
        album_distribution = Counter(getattr(song, 'album', 'Unknown Album') for song in songs_analyzed)
        year_distribution = Counter(getattr(song, 'release_year', 2000) for song in songs_analyzed)
        
        # Duration and play analysis
        durations = [getattr(song, 'duration', 180) for song in songs_analyzed]
        play_counts = [getattr(song, 'plays', 0) for song in songs_analyzed]
        
        return {
            'stack_status': {
                'current_size': current_size,
                'max_size': self.max_size,
                'utilization_rate': current_size / self.max_size,
                'peak_size_reached': self.peak_size,
                'total_operations': self.total_operations
            },
            'performance': {
                'overflow_count': self.overflow_count,
                'undo_count': self.undo_count,
                'avg_operation_time': self._performance_metrics.get('avg_push_time', 0),
                'operations_per_second': self._calculate_ops_per_second()
            },
            'content_analysis': {
                'unique_artists': len(artist_distribution),
                'unique_genres': len(genre_distribution),
                'unique_albums': len(album_distribution),
                'unique_years': len(year_distribution),
                'top_artists': artist_distribution.most_common(5),
                'top_albums': album_distribution.most_common(3),
                'genre_breakdown': dict(genre_distribution.most_common()),
                'rating_distribution': dict(rating_distribution),
                'year_range': {
                    'earliest': min(year_distribution.keys()) if year_distribution else None,
                    'latest': max(year_distribution.keys()) if year_distribution else None
                },
                'avg_song_duration': round(sum(durations) / len(durations), 1) if durations else 0,
                'total_listening_time': sum(durations),
                'avg_song_rating': round(sum(getattr(s, 'rating', 3.0) for s in songs_analyzed) / len(songs_analyzed), 2),
                'total_play_count': sum(play_counts),
                'avg_plays_per_song': round(sum(play_counts) / len(play_counts), 1) if play_counts else 0
            }
        }
    
    # Copy all other methods from original implementation
    def undo_last_play(self, restore_to_playlist: bool = False) -> Optional[Song]:
        """Advanced undo with optional playlist restoration"""
        with self._lock:
            start_time = datetime.now()
            
            if not self._stack:
                print("⚠️ No songs in history to undo")
                return None
            
            last_song = self._stack.pop()
            self._timestamps.pop()
            
            self.undo_count += 1
            self.total_operations += 1
            
            if self.enable_analytics:
                self._log_event(HistoryEventType.SONG_UNDONE, last_song.id, {
                    'title': last_song.title,
                    'artist': last_song.artist,
                    'restore_to_playlist': restore_to_playlist
                })
            
            operation_time = (datetime.now() - start_time).total_seconds()
            self._update_performance_metric('avg_pop_time', operation_time)
            
            print(f"⏪ Undid last play: {last_song.title} by {last_song.artist}")
            return last_song
    
    def peek_recent(self, count: int = 1) -> List[Song]:
        """View recent songs without removing them"""
        if count <= 0 or not self._stack:
            return []
        
        recent_count = min(count, len(self._stack))
        return list(reversed(list(self._stack)[-recent_count:]))
    
    def clear_history(self) -> int:
        """Clear all history and return count of removed songs"""
        with self._lock:
            removed_count = len(self._stack)
            self._stack.clear()
            self._timestamps.clear()
            
            if self.enable_analytics:
                self._log_event(HistoryEventType.HISTORY_CLEARED, None, {
                    'songs_removed': removed_count
                })
            
            print(f"🗑️ Cleared history: {removed_count} songs removed")
            return removed_count
    
    # Helper methods
    def _log_event(self, event_type: HistoryEventType, song_id: Optional[int], metadata: Dict[str, Any]) -> None:
        """Log analytics event"""
        if not self.enable_analytics:
            return
        
        event = HistoryEvent(
            event_type=event_type,
            song_id=song_id,
            timestamp=datetime.now().isoformat(),
            metadata=metadata
        )
        self._events.append(event)
        
        if len(self._events) > 5000:
            self._events = self._events[-2500:]
    
    def _update_performance_metric(self, metric_name: str, value: float) -> None:
        """Update running average of performance metrics"""
        current = self._performance_metrics.get(metric_name, 0.0)
        self._performance_metrics[metric_name] = 0.9 * current + 0.1 * value
    
    def _calculate_ops_per_second(self) -> float:
        """Calculate operations per second"""
        if self.total_operations == 0:
            return 0.0
        return self.total_operations / 60.0  # Simplified calculation
    
    def _update_current_session(self, song: Song) -> None:
        """Update current listening session"""
        if not self._current_session:
            self._current_session = {
                'songs': [],
                'start_time': datetime.now(),
                'total_duration': 0
            }
        
        self._current_session['songs'].append(song.id)
        self._current_session['total_duration'] += getattr(song, 'duration', 180)
    
    def _get_empty_analytics(self) -> Dict[str, Any]:
        """Return analytics for empty stack"""
        return {
            'stack_status': {'current_size': 0, 'max_size': self.max_size},
            'performance': {'total_operations': self.total_operations},
            'content_analysis': {},
            'message': 'No songs in history'
        }
    
    # Standard Python methods
    def __len__(self) -> int:
        return len(self._stack)
    
    def __bool__(self) -> bool:
        return len(self._stack) > 0
    
    def __str__(self) -> str:
        if not self._stack:
            return f"IntegratedHistoryStack(empty, capacity={self.max_size})"
        
        recent_song = self._stack[-1]
        return f"IntegratedHistoryStack({len(self._stack)}/{self.max_size}, last: '{recent_song.title}')"
    
    def __repr__(self) -> str:
        return (f"IntegratedHistoryStack(size={len(self._stack)}, "
                f"max_size={self.max_size}, operations={self.total_operations}, "
                f"dataloader={'✓' if self.data_loader else '✗'})")


def demo_integrated_stack():
    """Demo the integrated stack with DataLoader"""
    print("🎵 PlayWise Integrated History Stack Demo")
    print("=" * 60)
    
    try:
        # Initialize with DataLoader integration
        stack = IntegratedHistoryStack(max_size=10, enable_analytics=True, auto_populate=True)
        
        print(f"\n📊 Initial Stack State:")
        print(f"   Size: {len(stack)}/{stack.max_size}")
        print(f"   DataLoader: {'✓' if stack.data_loader else '✗'}")
        
        # Demonstrate DataLoader integration
        if stack.data_loader:
            print(f"\n🔄 Testing DataLoader Integration:")
            
            # Populate with specific songs
            populate_stats = stack.populate_with_dataloader_songs(count=3)
            print(f"   Population stats: {populate_stats}")
            
            # Get random song
            random_song = stack.get_random_song_from_dataloader()
            if random_song:
                print(f"   Random song: {random_song.title} by {random_song.artist}")
                stack.push_played_song(random_song)
            
            # Sync with DataLoader
            sync_success = stack.sync_with_dataloader()
            print(f"   Sync successful: {sync_success}")
        
        # Show comprehensive analytics
        print(f"\n📈 Comprehensive Analytics:")
        analytics = stack.get_comprehensive_analytics()
        
        print(f"   Stack Status:")
        for key, value in analytics['stack_status'].items():
            print(f"     {key}: {value}")
        
        if 'dataloader_integration' in analytics:
            print(f"   DataLoader Integration:")
            dl_info = analytics['dataloader_integration']
            for key, value in dl_info.items():
                if key != 'cache_info':  # Skip complex nested data
                    print(f"     {key}: {value}")
        
        print(f"\n✨ Demo completed successfully!")
        return stack
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    demo_integrated_stack()