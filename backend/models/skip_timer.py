# models/skip_timer.py - Skip Timer Implementation for PlayWise
"""
PlayWise - Skip Timer Implementation
Advanced playback control with 30-second skip restriction and timestamp tracking

Features:
- 30-second skip restriction logic
- Current playback time tracking
- Timer reset methods for new songs
- Skip attempt logging and analytics
- Integration-ready design for real data
- Comprehensive performance metrics
"""

import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class SkipResult(Enum):
    """Skip attempt result enumeration"""
    SUCCESS = "success"
    BLOCKED_TIME_RESTRICTION = "blocked_time"
    BLOCKED_NO_SONG = "blocked_no_song"
    BLOCKED_SONG_ENDED = "blocked_ended"


class PlaybackState(Enum):
    """Current playback state"""
    STOPPED = "stopped"
    PLAYING = "playing"
    PAUSED = "paused"
    LOADING = "loading"


@dataclass
class SkipAttempt:
    """
    Record of a skip attempt for analytics
    
    Time Complexity: O(1) for creation
    Space Complexity: O(1)
    """
    timestamp: datetime
    song_id: Optional[str]
    song_title: Optional[str]
    playback_position: float  # Seconds into the song
    skip_result: SkipResult
    time_remaining_for_skip: float  # Seconds until skip would be allowed
    reason: str


@dataclass
class PlaybackSession:
    """
    Current playback session data
    
    Time Complexity: O(1) for all operations
    Space Complexity: O(1)
    """
    song_id: Optional[str]
    song_title: Optional[str]
    song_duration: float  # Total song duration in seconds
    start_time: datetime  # When song started playing
    current_position: float  # Current position in seconds
    state: PlaybackState
    skip_eligible_time: datetime  # When skipping becomes allowed
    last_update: datetime  # Last position update


@dataclass
class SkipTimerMetrics:
    """
    Performance and usage metrics for skip timer
    
    Time Complexity: O(1) for calculation
    Space Complexity: O(1)
    """
    total_skip_attempts: int
    successful_skips: int
    blocked_skips: int
    total_playback_time: float  # Seconds
    average_listen_duration: float  # Seconds before skip
    skip_success_rate: float  # Percentage
    most_skipped_position: float  # Seconds into songs where most skips occur
    
    @property
    def block_rate(self) -> float:
        """Calculate skip block rate"""
        if self.total_skip_attempts == 0:
            return 0.0
        return (self.blocked_skips / self.total_skip_attempts) * 100


class IntegratedSkipTimer:
    """
    Integrated Skip Timer for PlayWise with 30-second restriction
    
    Features:
    - Enforces 30-second minimum listening time
    - Tracks current playback position
    - Logs all skip attempts for analytics
    - Handles pause/resume scenarios
    - Integration with PlayWise data structures
    
    Time Complexity: O(1) for all operations
    Space Complexity: O(n) where n = number of skip attempts logged
    """
    
    def __init__(self, skip_restriction_seconds: int = 30, data_loader=None):
        """
        Initialize Skip Timer with PlayWise integration
        
        Args:
            skip_restriction_seconds: Minimum listening time before skip allowed
            data_loader: PlayWise DataLoader instance for song information
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.skip_restriction_seconds = skip_restriction_seconds
        self.data_loader = data_loader
        
        # Current session tracking
        self.current_session: Optional[PlaybackSession] = None
        
        # Skip attempt history
        self.skip_attempts: List[SkipAttempt] = []
        
        # Performance tracking
        self.total_playback_sessions = 0
        self.total_listening_time = 0.0
        self.successful_skip_count = 0
        self.blocked_skip_count = 0
        
        # Analytics data
        self.skip_position_data = []  # Track where in songs users skip
        self.session_durations = []   # Track how long users listen
        
        # Configuration
        self.update_interval = 1.0  # Seconds between position updates
        self.last_position_update = time.time()
    
    def start_song(self, song_id: int, song_title: str = None, song_duration: float = 180.0) -> bool:
        """
        Start playing a new song and reset skip timer
        
        Args:
            song_id: Song ID from PlayWise database
            song_title: Song title (will fetch from data_loader if not provided)
            song_duration: Total song duration in seconds
        
        Returns:
            bool: True if successfully started
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # End current session if exists
        if self.current_session:
            self._end_current_session()
        
        # Get song info from data_loader if available
        if self.data_loader and not song_title:
            song = self.data_loader.get_song_by_id(song_id)
            if song:
                song_title = song.title
                # Use song duration if available in the song object
                if hasattr(song, 'duration') and song.duration:
                    song_duration = float(song.duration)
        
        # Create new session
        now = datetime.now()
        self.current_session = PlaybackSession(
            song_id=str(song_id),
            song_title=song_title or f"Song {song_id}",
            song_duration=song_duration,
            start_time=now,
            current_position=0.0,
            state=PlaybackState.PLAYING,
            skip_eligible_time=now + timedelta(seconds=self.skip_restriction_seconds),
            last_update=now
        )
        
        self.total_playback_sessions += 1
        self.last_position_update = time.time()
        
        return True
    
    def update_position(self, position_seconds: float) -> bool:
        """
        Update current playback position
        
        Args:
            position_seconds: Current position in seconds
        
        Returns:
            bool: True if position updated
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if not self.current_session:
            return False
        
        # Validate position
        if position_seconds < 0 or position_seconds > self.current_session.song_duration:
            return False
        
        # Update session
        self.current_session.current_position = position_seconds
        self.current_session.last_update = datetime.now()
        self.last_position_update = time.time()
        
        # Check if song ended naturally
        if position_seconds >= self.current_session.song_duration - 1.0:  # 1 second tolerance
            self._end_current_session()
        
        return True
    
    def attempt_skip(self) -> Tuple[SkipResult, str, float]:
        """
        Attempt to skip current song with restriction checking
        
        Returns:
            Tuple[SkipResult, str, float]: (result, reason, time_until_eligible)
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        now = datetime.now()
        
        # Check if song is playing
        if not self.current_session:
            attempt = SkipAttempt(
                timestamp=now,
                song_id=None,
                song_title=None,
                playback_position=0.0,
                skip_result=SkipResult.BLOCKED_NO_SONG,
                time_remaining_for_skip=0.0,
                reason="No song currently playing"
            )
            self.skip_attempts.append(attempt)
            return SkipResult.BLOCKED_NO_SONG, "No song currently playing", 0.0
        
        # Update current position based on elapsed time
        self._update_position_from_elapsed_time()
        
        # Check if song already ended
        if self.current_session.current_position >= self.current_session.song_duration:
            attempt = SkipAttempt(
                timestamp=now,
                song_id=self.current_session.song_id,
                song_title=self.current_session.song_title,
                playback_position=self.current_session.current_position,
                skip_result=SkipResult.BLOCKED_SONG_ENDED,
                time_remaining_for_skip=0.0,
                reason="Song has already ended"
            )
            self.skip_attempts.append(attempt)
            return SkipResult.BLOCKED_SONG_ENDED, "Song has already ended", 0.0
        
        # Check 30-second restriction
        time_until_eligible = (self.current_session.skip_eligible_time - now).total_seconds()
        
        if time_until_eligible > 0:
            # Skip blocked by time restriction
            attempt = SkipAttempt(
                timestamp=now,
                song_id=self.current_session.song_id,
                song_title=self.current_session.song_title,
                playback_position=self.current_session.current_position,
                skip_result=SkipResult.BLOCKED_TIME_RESTRICTION,
                time_remaining_for_skip=time_until_eligible,
                reason=f"Must listen for {time_until_eligible:.1f} more seconds"
            )
            self.skip_attempts.append(attempt)
            self.blocked_skip_count += 1
            
            return (
                SkipResult.BLOCKED_TIME_RESTRICTION, 
                f"Must listen for {time_until_eligible:.1f} more seconds",
                time_until_eligible
            )
        
        # Skip allowed - record successful skip
        attempt = SkipAttempt(
            timestamp=now,
            song_id=self.current_session.song_id,
            song_title=self.current_session.song_title,
            playback_position=self.current_session.current_position,
            skip_result=SkipResult.SUCCESS,
            time_remaining_for_skip=0.0,
            reason="Skip successful"
        )
        self.skip_attempts.append(attempt)
        self.successful_skip_count += 1
        
        # Record analytics data
        self.skip_position_data.append(self.current_session.current_position)
        
        # End current session
        self._end_current_session()
        
        return SkipResult.SUCCESS, "Skip successful", 0.0
    
    def pause_playback(self) -> bool:
        """Pause current playback (timer continues during pause)"""
        if not self.current_session or self.current_session.state == PlaybackState.PAUSED:
            return False
        
        self._update_position_from_elapsed_time()
        self.current_session.state = PlaybackState.PAUSED
        self.current_session.last_update = datetime.now()
        
        return True
    
    def resume_playback(self) -> bool:
        """Resume paused playback"""
        if not self.current_session or self.current_session.state != PlaybackState.PAUSED:
            return False
        
        self.current_session.state = PlaybackState.PLAYING
        self.current_session.last_update = datetime.now()
        self.last_position_update = time.time()
        
        return True
    
    def stop_playback(self) -> bool:
        """Stop current playback and end session"""
        if not self.current_session:
            return False
        
        self._end_current_session()
        return True
    
    def get_current_status(self) -> Dict:
        """Get current playback and skip timer status"""
        if not self.current_session:
            return {
                "playing": False,
                "song_id": None,
                "song_title": None,
                "current_position": 0.0,
                "song_duration": 0.0,
                "progress_percentage": 0.0,
                "skip_available": False,
                "time_until_skip": 0.0,
                "state": PlaybackState.STOPPED.value
            }
        
        self._update_position_from_elapsed_time()
        
        now = datetime.now()
        time_until_skip = max(0.0, (self.current_session.skip_eligible_time - now).total_seconds())
        progress = (self.current_session.current_position / self.current_session.song_duration) * 100
        
        return {
            "playing": self.current_session.state == PlaybackState.PLAYING,
            "song_id": self.current_session.song_id,
            "song_title": self.current_session.song_title,
            "current_position": self.current_session.current_position,
            "song_duration": self.current_session.song_duration,
            "progress_percentage": min(100.0, progress),
            "skip_available": time_until_skip <= 0,
            "time_until_skip": time_until_skip,
            "state": self.current_session.state.value
        }
    
    def get_skip_attempts_history(self, limit: int = 50) -> List[Dict]:
        """Get recent skip attempts for analytics"""
        recent_attempts = self.skip_attempts[-limit:] if limit > 0 else self.skip_attempts
        
        return [
            {
                "timestamp": attempt.timestamp.isoformat(),
                "song_id": attempt.song_id,
                "song_title": attempt.song_title,
                "position": attempt.playback_position,
                "result": attempt.skip_result.value,
                "time_remaining": attempt.time_remaining_for_skip,
                "reason": attempt.reason
            }
            for attempt in recent_attempts
        ]
    
    def get_performance_metrics(self) -> SkipTimerMetrics:
        """Calculate comprehensive performance metrics"""
        total_attempts = len(self.skip_attempts)
        blocked_attempts = sum(1 for attempt in self.skip_attempts 
                             if attempt.skip_result != SkipResult.SUCCESS)
        
        # Calculate average listen duration before skip
        if self.skip_position_data:
            avg_listen_duration = sum(self.skip_position_data) / len(self.skip_position_data)
            most_skipped_position = sorted(self.skip_position_data)[len(self.skip_position_data) // 2]
        else:
            avg_listen_duration = 0.0
            most_skipped_position = 0.0
        
        # Calculate success rate
        success_rate = (self.successful_skip_count / total_attempts * 100) if total_attempts > 0 else 0.0
        
        return SkipTimerMetrics(
            total_skip_attempts=total_attempts,
            successful_skips=self.successful_skip_count,
            blocked_skips=blocked_attempts,
            total_playback_time=self.total_listening_time,
            average_listen_duration=avg_listen_duration,
            skip_success_rate=success_rate,
            most_skipped_position=most_skipped_position
        )
    
    def get_comprehensive_analytics(self) -> Dict:
        """Get comprehensive analytics for the skip timer system"""
        metrics = self.get_performance_metrics()
        
        return {
            "skip_timer_metrics": {
                "total_skip_attempts": metrics.total_skip_attempts,
                "successful_skips": metrics.successful_skips,
                "blocked_skips": metrics.blocked_skips,
                "skip_success_rate": metrics.skip_success_rate,
                "block_rate": metrics.block_rate,
                "total_playback_time": metrics.total_playback_time,
                "average_listen_duration": metrics.average_listen_duration,
                "most_skipped_position": metrics.most_skipped_position
            },
            "session_info": {
                "total_sessions": self.total_playback_sessions,
                "current_session_active": self.current_session is not None,
                "restriction_seconds": self.skip_restriction_seconds
            },
            "recent_activity": self.get_skip_attempts_history(10)
        }
    
    def _update_position_from_elapsed_time(self):
        """Update current position based on elapsed time since last update"""
        if not self.current_session or self.current_session.state != PlaybackState.PLAYING:
            return
        
        current_time = time.time()
        elapsed = current_time - self.last_position_update
        
        # Update position
        new_position = self.current_session.current_position + elapsed
        new_position = min(new_position, self.current_session.song_duration)
        
        self.current_session.current_position = new_position
        self.current_session.last_update = datetime.now()
        self.last_position_update = current_time
    
    def _end_current_session(self):
        """End current playback session and update metrics"""
        if not self.current_session:
            return
        
        # Update final position
        self._update_position_from_elapsed_time()
        
        # Record session duration
        session_duration = self.current_session.current_position
        self.session_durations.append(session_duration)
        self.total_listening_time += session_duration
        
        # Clear current session
        self.current_session = None