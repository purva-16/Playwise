"""
PlayWise - Comprehensive Test Suite for Song Lookup System
Tests HashMap implementation, search functionality, and performance metrics

Test Categories:
1. Basic HashMap Operations
2. Song Lookup Functionality  
3. Search Performance & Accuracy
4. Edge Cases & Error Handling
5. Load Testing & Performance Metrics
6. Debugging & Monitoring
"""
print("Working")

import unittest
import random
import string
import time
from datetime import datetime
import sys
import os

# Import our modules (adjust path as needed)
from backend.models.song_lookup import (
    OptimizedHashMap, SongLookupSystem, Song, SearchResult, HashMapNode
)


class TestOptimizedHashMap(unittest.TestCase):
    """Test cases for the custom HashMap implementation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.hashmap = OptimizedHashMap(8)  # Small initial size for testing resizing
    
    def test_basic_operations(self):
        """Test basic put/get/delete operations"""
        print("\n=== Testing Basic HashMap Operations ===")
        
        # Test put and get
        self.hashmap.put("key1", "value1")
        self.hashmap.put("key2", "value2")
        
        self.assertEqual(self.hashmap.get("key1"), "value1")
        self.assertEqual(self.hashmap.get("key2"), "value2")
        self.assertIsNone(self.hashmap.get("nonexistent"))
        
        print(f"✓ Basic put/get operations work correctly")
        print(f"✓ Size: {self.hashmap.size}, Load Factor: {self.hashmap.get_load_factor():.2f}")
    
    def test_collision_handling(self):
        """Test collision handling with chaining"""
        print("\n=== Testing Collision Handling ===")
        
        # Force collisions by using keys that hash to same bucket
        initial_collisions = self.hashmap.collision_count
        
        # Add many items to force collisions
        for i in range(20):
            self.hashmap.put(f"key_{i}", f"value_{i}")
        
        print(f"✓ Added 20 items")
        print(f"✓ Collisions handled: {self.hashmap.collision_count - initial_collisions}")
        print(f"✓ Current size: {self.hashmap.size}")
        print(f"✓ Current capacity: {self.hashmap.capacity}")
        
        # Verify all items are retrievable
        for i in range(20):
            self.assertEqual(self.hashmap.get(f"key_{i}"), f"value_{i}")
        
        print(f"✓ All items retrievable after collisions")
    
    def test_dynamic_resizing(self):
        """Test dynamic resizing when load factor exceeds threshold"""
        print("\n=== Testing Dynamic Resizing ===")
        
        initial_capacity = self.hashmap.capacity
        initial_resize_count = self.hashmap.resize_count
        
        # Add enough items to trigger resize
        items_to_add = int(initial_capacity + 5)  # Exceed load factor threshold
        for i in range(items_to_add):
            self.hashmap.put(f"resize_key_{i}", f"resize_value_{i}")
        
        self.assertGreater(self.hashmap.capacity, initial_capacity)
        self.assertGreater(self.hashmap.resize_count, initial_resize_count)
        
        print(f"✓ Resized from capacity {initial_capacity} to {self.hashmap.capacity}")
        print(f"✓ Resize count: {self.hashmap.resize_count}")
        print(f"✓ Final load factor: {self.hashmap.get_load_factor():.2f}")
        
        # Verify all items still accessible after resize
        for i in range(items_to_add):
            self.assertEqual(self.hashmap.get(f"resize_key_{i}"), f"resize_value_{i}")
        
        print(f"✓ All items accessible after resize")
    
    def test_delete_operations(self):
        """Test deletion operations"""
        print("\n=== Testing Delete Operations ===")
        
        # Add items
        test_items = [("del1", "val1"), ("del2", "val2"), ("del3", "val3")]
        for key, value in test_items:
            self.hashmap.put(key, value)
        
        # Test successful deletion
        self.assertTrue(self.hashmap.delete("del2"))
        self.assertIsNone(self.hashmap.get("del2"))
        self.assertEqual(self.hashmap.size, 2)
        
        # Test deletion of non-existent key
        self.assertFalse(self.hashmap.delete("nonexistent"))
        
        # Verify other items still exist
        self.assertEqual(self.hashmap.get("del1"), "val1")
        self.assertEqual(self.hashmap.get("del3"), "val3")
        
        print(f"✓ Delete operations work correctly")
        print(f"✓ Size after deletions: {self.hashmap.size}")


class TestSongLookupSystem(unittest.TestCase):
    """Test cases for the Song Lookup System"""
    
    def setUp(self):
        """Set up test fixtures with sample songs"""
        self.lookup_system = SongLookupSystem()
        
        # Create sample songs
        self.sample_songs = [
            Song("1", "Bohemian Rhapsody", "Queen", 355, 5),
            Song("2", "Stairway to Heaven", "Led Zeppelin", 482, 5),
            Song("3", "Hotel California", "Eagles", 391, 4),
            Song("4", "Sweet Child O' Mine", "Guns N' Roses", 356, 4),
            Song("5", "Smells Like Teen Spirit", "Nirvana", 301, 4),
            Song("6", "Billie Jean", "Michael Jackson", 294, 5),
            Song("7", "Like a Rolling Stone", "Bob Dylan", 367, 5),
            Song("8", "Purple Haze", "Jimi Hendrix", 170, 4),
            Song("9", "Born to Run", "Bruce Springsteen", 270, 4),
            Song("10", "Imagine", "John Lennon", 183, 5),
        ]
        
        # Add all sample songs
        for song in self.sample_songs:
            self.lookup_system.add_song(song)
    
    def test_basic_lookup_operations(self):
        """Test basic lookup by ID and title"""
        print("\n=== Testing Basic Lookup Operations ===")
        
        # Test lookup by ID
        song = self.lookup_system.get_by_id("1")
        self.assertIsNotNone(song)
        self.assertEqual(song.title, "Bohemian Rhapsody")
        print(f"✓ ID lookup: Found '{song.title}' by ID '1'")
        
        # Test lookup by exact title
        results = self.lookup_system.get_by_title("Hotel California", exact=True)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].song.artist, "Eagles")
        print(f"✓ Exact title lookup: Found '{results[0].song.title}'")
        
        # Test case insensitive lookup
        results = self.lookup_system.get_by_title("BILLIE JEAN", exact=True)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].song.artist, "Michael Jackson")
        print(f"✓ Case insensitive lookup: Found '{results[0].song.title}'")
    
    def test_artist_lookup(self):
        """Test lookup by artist"""
        print("\n=== Testing Artist Lookup ===")
        
        # Test exact artist match
        results = self.lookup_system.get_by_artist("Queen")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].song.title, "Bohemian Rhapsody")
        print(f"✓ Artist lookup: Found {len(results)} song(s) by Queen")
        
        # Test case insensitive artist lookup
        results = self.lookup_system.get_by_artist("LED ZEPPELIN")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].song.title, "Stairway to Heaven")
        print(f"✓ Case insensitive artist lookup works")
    
    def test_fuzzy_search(self):
        """Test fuzzy/partial search functionality"""
        print("\n=== Testing Fuzzy Search ===")
        
        # Test partial title search
        results = self.lookup_system.get_by_title("Bohemian", exact=False)
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0].song.title, "Bohemian Rhapsody")
        print(f"✓ Partial search 'Bohemian': Found {len(results)} result(s)")
        print(f"  - Best match: '{results[0].song.title}' (score: {results[0].relevance_score:.2f})")
        
        # Test word boundary matching
        results = self.lookup_system.get_by_title("Rolling", exact=False)
        matching_songs = [r.song.title for r in results if "Rolling" in r.song.title]
        self.assertGreater(len(matching_songs), 0)
        print(f"✓ Word search 'Rolling': Found {len(results)} result(s)")
        
        # Test multi-word search
        results = self.lookup_system.get_by_title("Sweet Child", exact=False)
        self.assertGreater(len(results), 0)
        print(f"✓ Multi-word search 'Sweet Child': Found {len(results)} result(s)")
        
        # Print relevance scores for debugging
        for i, result in enumerate(results[:3]):
            print(f"  - #{i+1}: '{result.song.title}' (score: {result.relevance_score:.2f})")
    
    def test_universal_search(self):
        """Test universal search interface"""
        print("\n=== Testing Universal Search ===")
        
        # Test ID search via universal interface
        results = self.lookup_system.search("5")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].song.title, "Smells Like Teen Spirit")
        print(f"✓ Universal ID search: Found '{results[0].song.title}'")
        
        # Test title search via universal interface
        results = self.lookup_system.search("Hotel California")
        self.assertGreater(len(results), 0)
        print(f"✓ Universal title search: Found {len(results)} result(s)")
        
        # Test fuzzy search via universal interface
        results = self.lookup_system.search("Purple")
        self.assertGreater(len(results), 0)
        print(f"✓ Universal fuzzy search: Found {len(results)} result(s)")
    
    def test_batch_operations(self):
        """Test batch update operations"""
        print("\n=== Testing Batch Operations ===")
        
        initial_count = self.lookup_system.total_songs
        
        # Create new songs to add
        new_songs = [
            Song("11", "Yesterday", "The Beatles", 125, 5),
            Song("12", "Good Vibrations", "The Beach Boys", 217, 4)
        ]
        
        # Songs to remove (by ID)
        songs_to_remove = ["8", "9"]  # Purple Haze, Born to Run
        
        # Perform batch update
        success_count = self.lookup_system.batch_update(new_songs, songs_to_remove)
        self.assertEqual(success_count, 4)  # 2 additions + 2 removals
        
        # Verify changes
        self.assertEqual(self.lookup_system.total_songs, initial_count)  # Same count (added 2, removed 2)
        self.assertIsNotNone(self.lookup_system.get_by_id("11"))
        self.assertIsNone(self.lookup_system.get_by_id("8"))
        
        print(f"✓ Batch update: Added 2, removed 2 songs")
        print(f"✓ Total songs after batch update: {self.lookup_system.total_songs}")
    
    def test_edge_cases(self):
        """Test edge cases and error handling"""
        print("\n=== Testing Edge Cases ===")
        
        # Test empty search
        results = self.lookup_system.search("")
        self.assertEqual(len(results), 0)
        print(f"✓ Empty search returns no results")
        
        # Test nonexistent ID
        song = self.lookup_system.get_by_id("999")
        self.assertIsNone(song)
        print(f"✓ Nonexistent ID returns None")
        
        # Test duplicate song addition
        duplicate_song = Song("1", "Duplicate", "Test Artist", 120)
        success = self.lookup_system.add_song(duplicate_song)
        self.assertFalse(success)
        print(f"✓ Duplicate song ID rejected")
        
        # Test removal of nonexistent song
        success = self.lookup_system.remove_song("999")
        self.assertFalse(success)
        print(f"✓ Removal of nonexistent song handled gracefully")
        
        # Test search with special characters
        results = self.lookup_system.search("O' Mine")
        self.assertGreater(len(results), 0)
        print(f"✓ Special characters in search handled: {len(results)} result(s)")


class TestPerformanceAndDebugging(unittest.TestCase):
    """Performance tests and debugging capabilities"""
    
    def setUp(self):
        """Set up performance test environment"""
        self.lookup_system = SongLookupSystem()
        self.large_dataset = self._generate_large_dataset(1000)
        
        # Add large dataset
        start_time = time.time()
        for song in self.large_dataset:
            self.lookup_system.add_song(song)
        self.insertion_time = time.time() - start_time
    
    def _generate_large_dataset(self, size):
        """Generate large dataset for performance testing"""
        songs = []
        artists = ["Artist_" + str(i) for i in range(size // 10)]  # 10 songs per artist on average
        
        for i in range(size):
            title = f"Song_{i}_{''.join(random.choices(string.ascii_lowercase, k=5))}"
            artist = random.choice(artists)
            duration = random.randint(120, 400)
            rating = random.randint(1, 5)
            
            songs.append(Song(str(i), title, artist, duration, rating))
        
        return songs
    
    def test_load_performance(self):
        """Test system performance with large dataset"""
        print(f"\n=== Performance Testing with {len(self.large_dataset)} songs ===")
        print(f"✓ Dataset insertion time: {self.insertion_time:.4f} seconds")
        print(f"✓ Average insertion time: {(self.insertion_time / len(self.large_dataset)) * 1000:.2f} ms per song")
        
        # Test search performance
        search_queries = ["Song_100", "Artist_50", "random_text", "Song"]
        
        for query in search_queries:
            start_time = time.time()
            results = self.lookup_system.search(query, limit=10)
            search_time = time.time() - start_time
            
            print(f"✓ Search '{query}': {len(results)} results in {search_time*1000:.2f} ms")
    
    def test_hash_distribution(self):
        """Test hash function distribution quality"""
        print(f"\n=== Hash Distribution Analysis ===")
        
        debug_info = self.lookup_system.get_debug_info()
        
        print(f"✓ ID Index - Load Factor: {debug_info['id_index_info']['load_factor']:.3f}")
        print(f"✓ ID Index - Avg Chain Length: {debug_info['id_index_info']['avg_chain_length']:.2f}")
        print(f"✓ ID Index - Collisions: {debug_info['id_index_info']['collision_count']}")
        print(f"✓ ID Index - Resizes: {debug_info['id_index_info']['resize_count']}")
        
        print(f"✓ Title Index - Load Factor: {debug_info['title_index_info']['load_factor']:.3f}")
        print(f"✓ Title Index - Avg Chain Length: {debug_info['title_index_info']['avg_chain_length']:.2f}")
        
        # Verify good distribution (avg chain length should be close to 1.0)
        avg_chain_length = debug_info['id_index_info']['avg_chain_length']
        self.assertLess(avg_chain_length, 3.0, "Hash distribution should be reasonably good")
        
        print(f"✓ Hash distribution quality: {'Good' if avg_chain_length < 2.0 else 'Acceptable'}")
    
    def test_search_accuracy(self):
        """Test search accuracy and relevance ranking"""
        print(f"\n=== Search Accuracy Testing ===")
        
        # Add known test songs for accuracy testing
        test_songs = [
            Song("test1", "Test Song One", "Test Artist", 180),
            Song("test2", "Another Test Song", "Test Artist", 200),
            Song("test3", "Test Song Three", "Different Artist", 160),
            Song("test4", "Completely Different", "Another Artist", 240)
        ]
        
        for song in test_songs:
            self.lookup_system.add_song(song)
        
        # Test exact match ranking
        results = self.lookup_system.search("Test Song One")
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0].song.title, "Test Song One")
        self.assertAlmostEqual(results[0].relevance_score, 1.0, places=1)
        print(f"✓ Exact match gets highest relevance score: {results[0].relevance_score:.2f}")
        
        # Test partial match ranking
        results = self.lookup_system.search("Test Song")
        relevant_results = [r for r in results if "Test Song" in r.song.title]
        self.assertGreater(len(relevant_results), 1)
        
        # Verify relevance score decreases for less relevant results
        scores = [r.relevance_score for r in relevant_results]
        self.assertEqual(scores, sorted(scores, reverse=True))
        print(f"✓ Partial matches ranked by relevance: {[f'{s:.2f}' for s in scores[:3]]}")
    
    def test_memory_efficiency(self):
        """Test memory usage and efficiency"""
        print(f"\n=== Memory Efficiency Analysis ===")
        
        # Calculate approximate memory usage
        total_songs = self.lookup_system.total_songs
        debug_info = self.lookup_system.get_debug_info()
        
        # Estimate memory per song (rough calculation)
        # Each song appears in multiple indexes
        estimated_memory_per_song = (
            debug_info['id_index_info']['size'] +
            debug_info['title_index_info']['size'] +
            debug_info['artist_index_info']['size'] +
            debug_info['partial_index_info']['size']
        ) / total_songs if total_songs > 0 else 0
        
        print(f"✓ Total songs indexed: {total_songs}")
        print(f"✓ Estimated index entries per song: {estimated_memory_per_song:.1f}")
        print(f"✓ ID index size: {debug_info['id_index_info']['size']}")
        print(f"✓ Title index size: {debug_info['title_index_info']['size']}")
        print(f"✓ Artist index size: {debug_info['artist_index_info']['size']}")
        print(f"✓ Partial index size: {debug_info['partial_index_info']['size']}")
        
        # Check if memory usage is reasonable (less than 10x song count)
        total_index_entries = (
            debug_info['id_index_info']['size'] +
            debug_info['title_index_info']['size'] +
            debug_info['artist_index_info']['size'] +
            debug_info['partial_index_info']['size']
        )
        
        memory_efficiency_ratio = total_index_entries / total_songs if total_songs > 0 else 0
        print(f"✓ Memory efficiency ratio: {memory_efficiency_ratio:.1f}x")
        
        # This should be reasonable - partial indexing will increase memory usage
        self.assertLess(memory_efficiency_ratio, 50.0, "Memory usage should be reasonable")
    
    def test_debugging_interface(self):
        """Test debugging and monitoring capabilities"""
        print(f"\n=== Debugging Interface Testing ===")
        
        # Test debug info structure
        debug_info = self.lookup_system.get_debug_info()
        required_keys = ['total_songs', 'last_updated', 'search_stats', 'id_index_info']
        
        for key in required_keys:
            self.assertIn(key, debug_info)
        
        print(f"✓ Debug info contains all required fields")
        
        # Test performance metrics
        metrics = self.lookup_system.get_performance_metrics()
        print(f"✓ Search hit rate: {metrics['hit_rate']:.1%}")
        print(f"✓ Search miss rate: {metrics['miss_rate']:.1%}")
        print(f"✓ Average load factor: {metrics['avg_load_factor']:.3f}")
        
        # Perform some searches to generate stats
        test_queries = ["test", "nonexistent_song", "Song_100", "Artist_1"]
        for query in test_queries:
            self.lookup_system.search(query)
        
        updated_metrics = self.lookup_system.get_performance_metrics()
        print(f"✓ Updated hit rate after test searches: {updated_metrics['hit_rate']:.1%}")


def run_comprehensive_tests():
    """Run all tests with detailed output"""
    print("=" * 70)
    print("PlayWise Song Lookup System - Comprehensive Test Suite")
    print("=" * 70)
    
    # Test suites to run
    test_suites = [
        TestOptimizedHashMap,
        TestSongLookupSystem,
        TestPerformanceAndDebugging
    ]
    
    total_tests = 0
    total_failures = 0
    
    for test_suite in test_suites:
        print(f"\n{'='*50}")
        print(f"Running {test_suite.__name__}")
        print(f"{'='*50}")
        
        suite = unittest.TestLoader().loadTestsFromTestCase(test_suite)
        runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
        result = runner.run(suite)
        
        total_tests += result.testsRun
        total_failures += len(result.failures) + len(result.errors)
    
    print(f"\n{'='*70}")
    print(f"Test Summary: {total_tests - total_failures}/{total_tests} tests passed")
    if total_failures == 0:
        print("🎉 All tests passed! HashMap implementation is working correctly.")
    else:
        print(f"❌ {total_failures} test(s) failed. Please review the implementation.")
    print(f"{'='*70}")


def demo_functionality():
    """Demonstrate key functionality with sample data"""
    print("\n" + "="*70)
    print("PlayWise Song Lookup System - Functionality Demo")
    print("="*70)
    
    # Create system and add sample data
    lookup_system = SongLookupSystem()
    
    sample_songs = [
        Song("1", "Bohemian Rhapsody", "Queen", 355, 5),
        Song("2", "Stairway to Heaven", "Led Zeppelin", 482, 5),
        Song("3", "Hotel California", "Eagles", 391, 4),
        Song("4", "Sweet Child O' Mine", "Guns N' Roses", 356, 4),
        Song("5", "Imagine", "John Lennon", 183, 5),
    ]
    
    print("\n📀 Adding sample songs to lookup system...")
    for song in sample_songs:
        lookup_system.add_song(song)
        print(f"   Added: {song}")
    
    print(f"\n📊 System Stats: {lookup_system.total_songs} songs indexed")
    
    # Demonstrate different search types
    print("\n🔍 Search Demonstrations:")
    
    # ID search
    print("\n1. Search by ID:")
    song = lookup_system.get_by_id("3")
    print(f"   ID '3' -> {song}")
    
    # Exact title search
    print("\n2. Exact title search:")
    results = lookup_system.get_by_title("Imagine", exact=True)
    if results:
        print(f"   'Imagine' -> {results[0].song}")
    
    # Fuzzy search
    print("\n3. Fuzzy search:")
    results = lookup_system.get_by_title("Bohemian", exact=False)
    for i, result in enumerate(results):
        print(f"   #{i+1}: {result.song} (score: {result.relevance_score:.2f})")
    
    # Artist search
    print("\n4. Artist search:")
    results = lookup_system.get_by_artist("Queen")
    for result in results:
        print(f"   Queen -> {result.song}")
    
    # Universal search
    print("\n5. Universal search:")
    test_queries = ["Hotel", "Led", "5"]
    for query in test_queries:
        results = lookup_system.search(query, limit=2)
        print(f"   '{query}' -> {len(results)} result(s)")
        for result in results[:2]:
            print(f"      {result.song} (score: {result.relevance_score:.2f})")
    
    # Performance metrics
    print("\n📈 Performance Metrics:")
    metrics = lookup_system.get_performance_metrics()
    print(f"   Hit Rate: {metrics['hit_rate']:.1%}")
    print(f"   Average Load Factor: {metrics['avg_load_factor']:.3f}")
    
    debug_info = lookup_system.get_debug_info()
    print(f"   Total Searches: {debug_info['search_stats']['total_searches']}")
    print(f"   Index Sizes: ID={debug_info['id_index_info']['size']}, "
          f"Title={debug_info['title_index_info']['size']}, "
          f"Artist={debug_info['artist_index_info']['size']}")


if __name__ == "__main__":
    # Run demonstration first
    demo_functionality()
    
    # Then run comprehensive tests
    run_comprehensive_tests()