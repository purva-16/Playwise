"""
PlayWise Skip Timer - Test Module
Comprehensive testing and demonstration module separate from main implementation

This module provides:
- Complete test scenarios for skip timer functionality
- Performance benchmarking and metrics analysis
- Integration examples for real data usage
- Demo scenarios with various playback patterns
"""

import time
import random
from typing import List, Dict
from datetime import datetime, timedelta
print("running tests...")
# Import from main skip timer module
from backend.models.skip_timer import (
    SkipTimer, SkipResult, PlaybackState,
    create_skip_timer, simulate_playback_session
)


class SkipTimerTester:
    """
    Comprehensive testing suite for Skip Timer functionality
    """
    
    def __init__(self):
        self.test_results = []
        self.performance_data = []
    
    def run_all_tests(self) -> Dict:
        """Run complete test suite and return results"""
        print("=== PlayWise Skip Timer Test Suite ===\n")
        
        results = {
            "basic_functionality": self.test_basic_functionality(),
            "skip_restriction": self.test_skip_restriction(),
            "pause_resume": self.test_pause_resume_functionality(),
            "edge_cases": self.test_edge_cases(),
            "performance": self.test_performance(),
            "integration_scenarios": self.test_integration_scenarios()
        }
        
        return results
    
    def test_basic_functionality(self) -> Dict:
        """Test basic skip timer operations"""
        print("1. Testing Basic Functionality:")
        
        skip_timer = create_skip_timer(30)  # 30-second restriction
        results = {
            "start_song": False,
            "position_updates": False,
            "status_tracking": False,
            "stop_functionality": False
        }
        
        # Test song start
        success = skip_timer.start_song("test_001", "Test Song", 180.0)
        results["start_song"] = success
        print(f"   ✓ Song start: {'Success' if success else 'Failed'}")
        
        # Test position updates
        positions = [10.0, 20.0, 30.0, 45.0]
        update_success = all(skip_timer.update_position(pos) for pos in positions)
        results["position_updates"] = update_success
        print(f"   ✓ Position updates: {'Success' if update_success else 'Failed'}")
        
        # Test status tracking
        status = skip_timer.get_current_status()
        status_valid = (
            status["song_id"] == "test_001" and
            status["song_title"] == "Test Song" and
            status["song_duration"] == 180.0
        )
        results["status_tracking"] = status_valid
        print(f"   ✓ Status tracking: {'Success' if status_valid else 'Failed'}")
        
        # Test stop functionality
        stop_success = skip_timer.stop_playback()
        results["stop_functionality"] = stop_success
        print(f"   ✓ Stop functionality: {'Success' if stop_success else 'Failed'}")
        
        print()
        return results
    
    def test_skip_restriction(self) -> Dict:
        """Test 30-second skip restriction logic"""
        print("2. Testing Skip Restriction Logic:")
        
        skip_timer = create_skip_timer(30)
        results = {
            "early_skip_blocked": False,
            "late_skip_allowed": False,
            "timing_accuracy": False
        }
        
        # Start a song
        skip_timer.start_song("test_002", "Restriction Test", 180.0)
        
        # Test early skip (should be blocked)
        skip_timer.update_position(15.0)  # 15 seconds in
        result, reason, time_remaining = skip_timer.attempt_skip()
        
        early_blocked = (result == SkipResult.BLOCKED_TIME_RESTRICTION and time_remaining > 0)
        results["early_skip_blocked"] = early_blocked
        print(f"   ✓ Early skip blocked: {'Success' if early_blocked else 'Failed'}")
        print(f"     Reason: {reason}")
        
        # Test skip after restriction period
        skip_timer.update_position(35.0)  # 35 seconds in
        result, reason, time_remaining = skip_timer.attempt_skip()
        
        late_allowed = (result == SkipResult.SUCCESS and time_remaining == 0)
        results["late_skip_allowed"] = late_allowed
        print(f"   ✓ Late skip allowed: {'Success' if late_allowed else 'Failed'}")
        print(f"     Reason: {reason}")
        
        # Test timing accuracy
        skip_timer.start_song("test_003", "Timing Test", 180.0)
        start_time = time.time()
        
        # Wait exactly 30 seconds (simulate)
        skip_timer.update_position(30.0)
        result, reason, time_remaining = skip_timer.attempt_skip()
        
        timing_accurate = (result == SkipResult.SUCCESS and abs(time_remaining) < 1.0)
        results["timing_accuracy"] = timing_accurate
        print(f"   ✓ Timing accuracy: {'Success' if timing_accurate else 'Failed'}")
        
        print()
        return results
    
    def test_pause_resume_functionality(self) -> Dict:
        """Test pause and resume functionality"""
        print("3. Testing Pause/Resume Functionality:")
        
        skip_timer = create_skip_timer(30)
        results = {
            "pause_functionality": False,
            "resume_functionality": False,
            "timer_during_pause": False
        }
        
        # Start song and play for 20 seconds
        skip_timer.start_song("test_004", "Pause Test", 180.0)
        skip_timer.update_position(20.0)
        
        # Test pause
        pause_success = skip_timer.pause_playback()
        status_after_pause = skip_timer.get_current_status()
        
        pause_valid = (pause_success and status_after_pause["state"] == "paused")
        results["pause_functionality"] = pause_valid
        print(f"   ✓ Pause functionality: {'Success' if pause_valid else 'Failed'}")
        
        # Test resume
        resume_success = skip_timer.resume_playback()
        status_after_resume = skip_timer.get_current_status()
        
        resume_valid = (resume_success and status_after_resume["state"] == "playing")
        results["resume_functionality"] = resume_valid
        print(f"   ✓ Resume functionality: {'Success' if resume_valid else 'Failed'}")
        
        # Test that timer continues during pause (restriction still applies)
        skip_timer.update_position(25.0)  # Still under 30 seconds
        result, reason, time_remaining = skip_timer.attempt_skip()
        
        timer_continues = (result == SkipResult.BLOCKED_TIME_RESTRICTION)
        results["timer_during_pause"] = timer_continues
        print(f"   ✓ Timer during pause: {'Success' if timer_continues else 'Failed'}")
        
        print()
        return results
    
    def test_edge_cases(self) -> Dict:
        """Test edge cases and error handling"""
        print("4. Testing Edge Cases:")
        
        skip_timer = create_skip_timer(30)
        results = {
            "no_song_skip": False,
            "ended_song_skip": False,
            "invalid_position": False,
            "multiple_starts": False
        }
        
        # Test skip with no song playing
        result, reason, _ = skip_timer.attempt_skip()
        no_song_handled = (result == SkipResult.BLOCKED_NO_SONG)
        results["no_song_skip"] = no_song_handled
        print(f"   ✓ No song skip handling: {'Success' if no_song_handled else 'Failed'}")
        
        # Test skip after song ended
        skip_timer.start_song("test_005", "End Test", 60.0)
        skip_timer.update_position(65.0)  # Past song duration
        result, reason, _ = skip_timer.attempt_skip()
        
        ended_handled = (result == SkipResult.BLOCKED_SONG_ENDED)
        results["ended_song_skip"] = ended_handled
        print(f"   ✓ Ended song skip: {'Success' if ended_handled else 'Failed'}")
        
        # Test invalid position updates
        skip_timer.start_song("test_006", "Invalid Test", 180.0)
        invalid_update = not skip_timer.update_position(-10.0)  # Negative position
        results["invalid_position"] = invalid_update
        print(f"   ✓ Invalid position handling: {'Success' if invalid_update else 'Failed'}")
        
        # Test multiple song starts (should replace current)
        skip_timer.start_song("test_007", "First Song", 180.0)
        skip_timer.start_song("test_008", "Second Song", 120.0)
        status = skip_timer.get_current_status()
        
        multiple_handled = (status["song_id"] == "test_008")
        results["multiple_starts"] = multiple_handled
        print(f"   ✓ Multiple starts handling: {'Success' if multiple_handled else 'Failed'}")
        
        print()
        return results
    
    # def test_performance(self) -> Dict:
    #     """Test performance with multiple operations"""
    #     print("5. Testing