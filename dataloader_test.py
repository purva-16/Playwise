"""
Test Module for DataLoader Service
Comprehensive testing with sample JSON data
Author: PlayWise Development Team
Date: 2025
"""

import sys
import os
import time
import json
from typing import List, Dict

# Add the parent directory to sys.path to import the service
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.models.data_loader import DataLoader, get_data_loader, reset_data_loader, DataLoaderError


class DataLoaderTestSuite:
    """Comprehensive test suite for DataLoader service"""
    
    def __init__(self):
        self.test_results = []
        self.test_json_path = "test_data/sample_songs_test.json"
        
    def create_test_json_file(self) -> str:
        """Create a test JSON file with sample data"""
        
        # Create test directory if it doesn't exist
        os.makedirs("test_data", exist_ok=True)
        
        # Sample JSON data matching your structure
        test_songs = [
            {
                "id": 1,
                "title": "Blinding Lights",
                "artist": "The Weeknd",
                "duration": 200,
                "genre": "Pop",
                "release_year": 2019,
                "rating": 4.2,
                "plays": 7057,
                "added_timestamp": "2025-07-26T09:26:33.933502",
                "album": "Blinding Lights Album",
                "duration_formatted": "3:20"
            },
            {
                "id": 2,
                "title": "Shape of You",
                "artist": "Ed Sheeran",
                "duration": 233,
                "genre": "Pop",
                "release_year": 2017,
                "rating": 4.5,
                "plays": 12543,
                "added_timestamp": "2025-07-25T14:15:22.123456",
                "album": "÷ (Divide)",
                "duration_formatted": "3:53"
            },
            {
                "id": 3,
                "title": "Bohemian Rhapsody",
                "artist": "Queen",
                "duration": 355,
                "genre": "Rock",
                "release_year": 1975,
                "rating": 4.9,
                "plays": 25687,
                "added_timestamp": "2025-07-24T18:30:45.789012",
                "album": "A Night at the Opera",
                "duration_formatted": "5:55"
            },
            {
                "id": 4,
                "title": "Hotel California",
                "artist": "Eagles",
                "duration": 391,
                "genre": "Rock",
                "release_year": 1976,
                "rating": 4.8,
                "plays": 18934,
                "added_timestamp": "2025-07-23T12:45:30.345678",
                "album": "Hotel California",
                "duration_formatted": "6:31"
            },
            {
                "id": 5,
                "title": "Billie Jean",
                "artist": "Michael Jackson",
                "duration": 294,
                "genre": "Pop",
                "release_year": 1982,
                "rating": 4.7,
                "plays": 22156,
                "added_timestamp": "2025-07-22T16:20:15.567890",
                "album": "Thriller",
                "duration_formatted": "4:54"
            },
            {
                "id": 6,
                "title": "Stairway to Heaven",
                "artist": "Led Zeppelin",
                "duration": 482,
                "genre": "Rock",
                "release_year": 1971,
                "rating": 4.9,
                "plays": 31245,
                "added_timestamp": "2025-07-21T20:10:05.234567",
                "album": "Led Zeppelin IV",
                "duration_formatted": "8:02"
            },
            {
                "id": 7,
                "title": "Imagine",
                "artist": "John Lennon",
                "duration": 183,
                "genre": "Folk",
                "release_year": 1971,
                "rating": 4.6,
                "plays": 15678,
                "added_timestamp": "2025-07-20T11:35:50.876543",
                "album": "Imagine",
                "duration_formatted": "3:03"
            },
            {
                "id": 8,
                "title": "Sweet Child O' Mine",
                "artist": "Guns N' Roses",
                "duration": 356,
                "genre": "Rock",
                "release_year": 1987,
                "rating": 4.4,
                "plays": 19823,
                "added_timestamp": "2025-07-19T15:25:40.456789",
                "album": "Appetite for Destruction",
                "duration_formatted": "5:56"
            },
            {
                "id": 9,
                "title": "Yesterday",
                "artist": "The Beatles",
                "duration": 125,
                "genre": "Folk",
                "release_year": 1965,
                "rating": 4.3,
                "plays": 13567,
                "added_timestamp": "2025-07-18T09:15:25.123789",
                "album": "Help!",
                "duration_formatted": "2:05"
            },
            {
                "id": 10,
                "title": "Thunderstruck",
                "artist": "AC/DC",
                "duration": 292,
                "genre": "Rock",
                "release_year": 1990,
                "rating": 4.1,
                "plays": 17234,
                "added_timestamp": "2025-07-17T13:40:10.987654",
                "album": "The Razors Edge",
                "duration_formatted": "4:52"
            }
        ]
        
        # Write to test JSON file
        with open(self.test_json_path, 'w', encoding='utf-8') as f:
            json.dump(test_songs, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Created test JSON file: {self.test_json_path}")
        return self.test_json_path
    
    def run_basic_loading_tests(self):
        """Test basic data loading functionality"""
        print("\n🧪 RUNNING BASIC LOADING TESTS")
        print("=" * 60)
        
        # Test 1: Create DataLoader instance
        print("\n📝 Test 1: DataLoader Initialization")
        data_loader = DataLoader(self.test_json_path)
        print(f"✅ DataLoader created successfully")
        print(f"📁 JSON file path: {data_loader.json_file_path}")
        print(f"🔄 Is loaded: {data_loader.is_loaded()}")
        
        # Test 2: Load data
        print("\n📊 Test 2: Loading JSON Data")
        start_time = time.time()
        stats = data_loader.load_data()
        load_time = time.time() - start_time
        
        print(f"✅ Data loaded successfully!")
        print(f"⏱️  Load time: {stats.load_time:.4f} seconds")
        print(f"🎵 Total songs: {stats.total_songs}")
        print(f"📁 File size: {stats.file_size_mb:.4f} MB")
        print(f"🎨 Unique artists: {stats.unique_artists}")
        print(f"🎭 Unique genres: {stats.unique_genres}")
        print(f"⭐ Average rating: {stats.avg_rating}")
        print(f"⏱️  Total duration: {stats.total_duration_minutes} minutes")
        print(f"❌ Validation errors: {stats.validation_errors}")
        
        # Test 3: Cache performance
        print("\n🚀 Test 3: Cache Performance")
        start_time = time.time()
        stats_cached = data_loader.load_data()  # Should use cache
        cached_time = time.time() - start_time
        
        print(f"⚡ Cached load time: {cached_time:.6f} seconds")
        print(f"📈 Performance improvement: {(stats.load_time/max(cached_time, 0.000001)):.1f}x faster")
        
        return data_loader
    
    def run_data_access_tests(self, data_loader: DataLoader):
        """Test data access methods"""
        print("\n🔍 RUNNING DATA ACCESS TESTS")
        print("=" * 60)
        
        # Test 1: Get all songs
        print("\n📝 Test 1: Get All Songs")
        all_songs = data_loader.get_all_songs()
        print(f"✅ Retrieved {len(all_songs)} songs")
        
        if all_songs:
            sample_song = all_songs[0]
            print(f"🎵 Sample song: {sample_song}")
            print(f"   📊 ID: {sample_song.id}")
            print(f"   🎼 Title: {sample_song.title}")
            print(f"   🎨 Artist: {sample_song.artist}")
            print(f"   ⏱️  Duration: {sample_song.duration}s")
            print(f"   🎭 Genre: {sample_song.genre}")
            print(f"   📅 Year: {sample_song.release_year}")
            print(f"   ⭐ Rating: {sample_song.rating}")
        
        # Test 2: Get song by ID
        print("\n🔍 Test 2: Get Song by ID")
        test_id = 1
        song_by_id = data_loader.get_song_by_id(test_id)
        if song_by_id:
            print(f"✅ Found song ID {test_id}: {song_by_id}")
        else:
            print(f"❌ Song ID {test_id} not found")
        
        # Test 3: Get songs by artist
        print("\n🎨 Test 3: Get Songs by Artist")
        test_artist = "The Weeknd"
        artist_songs = data_loader.get_songs_by_artist(test_artist)
        print(f"✅ Found {len(artist_songs)} songs by {test_artist}")
        for song in artist_songs:
            print(f"   🎵 {song.title}")
        
        # Test 4: Get songs by genre
        print("\n🎭 Test 4: Get Songs by Genre")
        test_genre = "Rock"
        genre_songs = data_loader.get_songs_by_genre(test_genre)
        print(f"✅ Found {len(genre_songs)} {test_genre} songs")
        for song in genre_songs:
            print(f"   🎵 {song.title} by {song.artist}")
        
        # Test 5: Get unique artists and genres
        print("\n📊 Test 5: Get Unique Artists and Genres")
        unique_artists = data_loader.get_unique_artists()
        unique_genres = data_loader.get_unique_genres()
        print(f"✅ Unique artists: {sorted(unique_artists)}")
        print(f"✅ Unique genres: {sorted(unique_genres)}")
        
        # Test 6: Search functionality
        print("\n🔍 Test 6: Search Functionality")
        search_queries = ["Queen", "Hotel", "Rock"]
        
        for query in search_queries:
            search_results = data_loader.search_songs(query)
            print(f"🔎 Search '{query}': Found {len(search_results)} results")
            for song in search_results[:3]:  # Show first 3 results
                print(f"   🎵 {song.title} by {song.artist} ({song.genre})")
    
    def run_error_handling_tests(self):
        """Test error handling and edge cases"""
        print("\n⚠️  RUNNING ERROR HANDLING TESTS")
        print("=" * 60)
        
        # Test 1: Non-existent file
        print("\n📝 Test 1: Non-existent File")
        try:
            bad_loader = DataLoader("non_existent_file.json")
            bad_loader.load_data()
            print("❌ Should have raised DataLoaderError")
        except DataLoaderError as e:
            print(f"✅ Correctly caught error: {e}")
        
        # Test 2: Invalid JSON structure
        print("\n📝 Test 2: Invalid JSON Structure")
        invalid_json_path = "test_data/invalid_test.json"
        
        # Create invalid JSON (not an array)
        with open(invalid_json_path, 'w') as f:
            json.dump({"songs": []}, f)  # Object instead of array
        
        try:
            invalid_loader = DataLoader(invalid_json_path)
            invalid_loader.load_data()
            print("❌ Should have raised DataLoaderError")
        except DataLoaderError as e:
            print(f"✅ Correctly caught invalid structure error: {e}")
        finally:
            # Clean up
            if os.path.exists(invalid_json_path):
                os.remove(invalid_json_path)
        
        # Test 3: Malformed JSON
        print("\n📝 Test 3: Malformed JSON")
        malformed_json_path = "test_data/malformed_test.json"
        
        # Create malformed JSON
        with open(malformed_json_path, 'w') as f:
            f.write('{"invalid": json content}')  # Invalid JSON syntax
        
        try:
            malformed_loader = DataLoader(malformed_json_path)
            malformed_loader.load_data()
            print("❌ Should have raised DataLoaderError")
        except DataLoaderError as e:
            print(f"✅ Correctly caught malformed JSON error: {e}")
        finally:
            # Clean up
            if os.path.exists(malformed_json_path):
                os.remove(malformed_json_path)
        
        # Test 4: Missing required fields
        print("\n📝 Test 4: Missing Required Fields")
        incomplete_json_path = "test_data/incomplete_test.json"
        
        # Create JSON with missing required fields
        incomplete_songs = [
            {"id": 1, "title": "Test Song"},  # Missing artist and duration
            {"id": 2, "title": "Another Song", "artist": "Test Artist", "duration": 180}  # Complete
        ]
        
        with open(incomplete_json_path, 'w') as f:
            json.dump(incomplete_songs, f)
        
        try:
            incomplete_loader = DataLoader(incomplete_json_path)
            stats = incomplete_loader.load_data()
            print(f"✅ Handled incomplete data: {stats.validation_errors} validation errors")
            print(f"   📊 Successfully loaded: {stats.total_songs} songs")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
        finally:
            # Clean up
            if os.path.exists(incomplete_json_path):
                os.remove(incomplete_json_path)
    
    def run_performance_tests(self, data_loader: DataLoader):
        """Test performance characteristics"""
        print("\n⚡ RUNNING PERFORMANCE TESTS")
        print("=" * 60)
        
        # Test 1: Multiple load operations
        print("\n📝 Test 1: Multiple Load Operations")
        load_times = []
        for i in range(5):
            start_time = time.time()
            data_loader.load_data()  # Should use cache after first load
            load_time = time.time() - start_time
            load_times.append(load_time)
            print(f"   Load {i+1}: {load_time:.6f}s")
        
        print(f"✅ Average cached load time: {sum(load_times[1:])/4:.6f}s")
        
        # Test 2: Data access performance
        print("\n📝 Test 2: Data Access Performance")
        
        # Test ID lookup performance
        start_time = time.time()
        for i in range(1, 11):  # Test all 10 songs
            song = data_loader.get_song_by_id(i)
        id_lookup_time = time.time() - start_time
        print(f"✅ ID lookup (10 operations): {id_lookup_time:.6f}s")
        
        # Test artist search performance
        start_time = time.time()
        for artist in data_loader.get_unique_artists():
            songs = data_loader.get_songs_by_artist(artist)
        artist_search_time = time.time() - start_time
        print(f"✅ Artist search (all artists): {artist_search_time:.6f}s")
        
        # Test genre search performance
        start_time = time.time()
        for genre in data_loader.get_unique_genres():
            songs = data_loader.get_songs_by_genre(genre)
        genre_search_time = time.time() - start_time
        print(f"✅ Genre search (all genres): {genre_search_time:.6f}s")
        
        # Test text search performance
        search_queries = ["Rock", "Pop", "Queen", "Hotel", "Guitar"]
        start_time = time.time()
        for query in search_queries:
            results = data_loader.search_songs(query)
        search_time = time.time() - start_time
        print(f"✅ Text search (5 queries): {search_time:.6f}s")
    
    def run_singleton_tests(self):
        """Test singleton pattern functionality"""
        print("\n🔄 RUNNING SINGLETON TESTS")
        print("=" * 60)
        
        # Test 1: Singleton instance creation
        print("\n📝 Test 1: Singleton Instance Creation")
        loader1 = get_data_loader(self.test_json_path)
        loader2 = get_data_loader("different_path.json")  # Should ignore new path
        
        print(f"✅ Loader1 ID: {id(loader1)}")
        print(f"✅ Loader2 ID: {id(loader2)}")
        print(f"✅ Same instance: {loader1 is loader2}")
        
        # Test 2: Singleton reset
        print("\n📝 Test 2: Singleton Reset")
        reset_data_loader()
        loader3 = get_data_loader(self.test_json_path)
        
        print(f"✅ Loader3 ID: {id(loader3)}")
        print(f"✅ Different from previous: {loader3 is not loader1}")
        
        # Load data in singleton
        stats = loader3.load_data()
        print(f"✅ Singleton loaded {stats.total_songs} songs")
    
    def run_data_integrity_tests(self, data_loader: DataLoader):
        """Test data integrity and validation"""
        print("\n🔍 RUNNING DATA INTEGRITY TESTS")
        print("=" * 60)
        
        # Test 1: Data integrity validation
        print("\n📝 Test 1: Data Integrity Validation")
        integrity_report = data_loader.validate_data_integrity()
        
        print(f"✅ Total songs: {integrity_report['total_songs']}")
        print(f"✅ Duplicate IDs: {integrity_report['duplicate_ids']}")
        print(f"✅ Empty titles: {integrity_report['empty_titles']}")
        print(f"✅ Empty artists: {integrity_report['empty_artists']}")
        print(f"✅ Data is valid: {integrity_report['is_valid']}")
        
        if integrity_report['issues']:
            print("⚠️  Issues found:")
            for issue in integrity_report['issues']:
                print(f"   - {issue}")
        
        # Test 2: Cache consistency
        print("\n📝 Test 2: Cache Consistency")
        cache_info = data_loader.get_cache_info()
        
        print(f"✅ Cache loaded: {cache_info['is_loaded']}")
        print(f"✅ Songs in main list: {cache_info['memory_usage']['songs_list']}")
        print(f"✅ Songs in ID index: {cache_info['memory_usage']['id_index']}")
        print(f"✅ Artists in index: {cache_info['memory_usage']['artist_index']}")
        print(f"✅ Genres in index: {cache_info['memory_usage']['genre_index']}")
        
        # Verify consistency
        consistency_check = (
            cache_info['memory_usage']['songs_list'] == 
            cache_info['memory_usage']['id_index'] == 
            cache_info['total_songs']
        )
        print(f"✅ Cache consistency: {consistency_check}")
    
    def run_export_summary_tests(self, data_loader: DataLoader):
        """Test data export and summary functionality"""
        print("\n📊 RUNNING EXPORT SUMMARY TESTS")
        print("=" * 60)
        
        # Test 1: Export comprehensive summary
        print("\n📝 Test 1: Export Comprehensive Summary")
        summary = data_loader.export_summary()
        
        if 'error' in summary:
            print(f"❌ Export error: {summary['error']}")
            return
        
        print("✅ Load Statistics:")
        if summary['load_stats']:
            stats = summary['load_stats']
            print(f"   🎵 Total songs: {stats['total_songs']}")
            print(f"   ⏱️  Load time: {stats['load_time']}s")
            print(f"   📁 File size: {stats['file_size_mb']} MB")
            print(f"   ⭐ Average rating: {stats['avg_rating']}")
        
        print("\n✅ Top Artists:")
        for artist, count in summary['top_artists'][:5]:
            print(f"   🎨 {artist}: {count} songs")
        
        print("\n✅ Genre Distribution:")
        for genre, count in summary['genre_distribution']:
            print(f"   🎭 {genre}: {count} songs")
        
        print("\n✅ Rating Distribution:")
        for range_name, count in summary['rating_distribution'].items():
            print(f"   ⭐ {range_name}: {count} songs")
        
        print("\n✅ Year Range:")
        year_range = summary['year_range']
        print(f"   📅 Earliest: {year_range['earliest']}")
        print(f"   📅 Latest: {year_range['latest']}")
    
    def run_edge_case_tests(self, data_loader: DataLoader):
        """Test edge cases and boundary conditions"""
        print("\n🎯 RUNNING EDGE CASE TESTS")
        print("=" * 60)
        
        # Test 1: Search with empty query
        print("\n📝 Test 1: Empty Search Query")
        empty_results = data_loader.search_songs("")
        print(f"✅ Empty query results: {len(empty_results)} songs")
        
        # Test 2: Search non-existent data
        print("\n📝 Test 2: Search Non-existent Data")
        no_results = data_loader.search_songs("NonExistentArtist123")
        print(f"✅ Non-existent search results: {len(no_results)} songs")
        
        # Test 3: Get non-existent song by ID
        print("\n📝 Test 3: Non-existent Song ID")
        missing_song = data_loader.get_song_by_id(9999)
        print(f"✅ Non-existent ID result: {missing_song}")
        
        # Test 4: Get songs by non-existent artist
        print("\n📝 Test 4: Non-existent Artist")
        no_artist_songs = data_loader.get_songs_by_artist("NonExistentArtist")
        print(f"✅ Non-existent artist results: {len(no_artist_songs)} songs")
        
        # Test 5: Get songs by non-existent genre
        print("\n📝 Test 5: Non-existent Genre")
        no_genre_songs = data_loader.get_songs_by_genre("NonExistentGenre")
        print(f"✅ Non-existent genre results: {len(no_genre_songs)} songs")
        
        # Test 6: Custom search fields
        print("\n📝 Test 6: Custom Search Fields")
        custom_search = data_loader.search_songs("Rock", search_fields=['genre'])
        print(f"✅ Genre-only search for 'Rock': {len(custom_search)} songs")
        
        album_search = data_loader.search_songs("Hotel", search_fields=['album'])
        print(f"✅ Album-only search for 'Hotel': {len(album_search)} songs")
    
    def cleanup_test_files(self):
        """Clean up test files"""
        print("\n🧹 CLEANING UP TEST FILES")
        print("=" * 60)
        
        files_to_remove = [
            self.test_json_path,
            "test_data/invalid_test.json",
            "test_data/malformed_test.json",
            "test_data/incomplete_test.json"
        ]
        
        for file_path in files_to_remove:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"🗑️  Removed: {file_path}")
        
        # Remove test directory if empty
        if os.path.exists("test_data") and not os.listdir("test_data"):
            os.rmdir("test_data")
            print("🗑️  Removed empty test_data directory")
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n🚀 STARTING COMPREHENSIVE DATALOADER TEST SUITE")
        print("=" * 80)
        
        try:
            # Create test data
            self.create_test_json_file()
            
            # Run basic loading tests
            data_loader = self.run_basic_loading_tests()
            
            # Run data access tests
            self.run_data_access_tests(data_loader)
            
            # Run error handling tests
            self.run_error_handling_tests()
            
            # Run performance tests
            self.run_performance_tests(data_loader)
            
            # Run singleton tests
            self.run_singleton_tests()
            
            # Run data integrity tests
            self.run_data_integrity_tests(data_loader)
            
            # Run export summary tests
            self.run_export_summary_tests(data_loader)
            
            # Run edge case tests
            self.run_edge_case_tests(data_loader)
            
            print("\n✅ ALL TESTS COMPLETED SUCCESSFULLY!")
            print("=" * 80)
            
        except Exception as e:
            print(f"\n❌ TEST SUITE FAILED: {e}")
            print("=" * 80)
        
        finally:
            # Clean up test files
            self.cleanup_test_files()


def main():
    """Main function to run the test suite"""
    test_suite = DataLoaderTestSuite()
    test_suite.run_all_tests()


if __name__ == "__main__":
    main()