# app.py - Main Flask Application
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import os
import sys
from datetime import datetime



# Import integrated modules

from models.data_loader import get_data_loader
from models.song import Song
from models.history_stack import IntegratedHistoryStack
from models.song_rating import IntegratedSongRatingTree
from models.song_lookup import SongLookupSystem 
from models.skip_timer import IntegratedSkipTimer


app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Global services - Initialize once
data_loader = None
history_stack = None
rating_tree = None
lookup_system = None
skip_timer = None  # Placeholder for skip timer service

def initialize_services():
    """Initialize all PlayWise services"""
    global data_loader, history_stack, rating_tree, lookup_system, skip_timer
    
    try:
        print("🚀 Initializing PlayWise services...")
        
        # Initialize DataLoader
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
        json_path = os.path.join(repo_root, "data", "sample_songs.json")
        data_loader = get_data_loader(json_path)
        
        # Initialize integrated modules
        history_stack = IntegratedHistoryStack(
            max_size=50, 
            enable_analytics=True, 
            data_loader=data_loader,
            auto_populate=True
        )
        
        rating_tree = IntegratedSongRatingTree(
            data_loader=data_loader,
            auto_populate=True
        )

        skip_timer = IntegratedSkipTimer(
            skip_restriction_seconds=30,
            data_loader=data_loader
        )
        
        lookup_system = SongLookupSystem(data_loader=data_loader)
        
        print("✅ All services initialized successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Service initialization failed: {e}")
        return False

# API Routes
@app.route('/')
def index():
    """Serve the main frontend page"""
    return render_template('index.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'data_loader': data_loader is not None and data_loader.is_loaded(),
            'history_stack': history_stack is not None,
            'rating_tree': rating_tree is not None,
            'lookup_system': lookup_system is not None
        }
    })

@app.route('/api/stats')
def get_system_stats():
    """Get comprehensive system statistics"""
    try:
        stats = {
            'data_loader': {
                'total_songs': len(data_loader.get_all_songs()) if data_loader else 0,
                'is_loaded': data_loader.is_loaded() if data_loader else False,
                'unique_artists': len(data_loader.get_unique_artists()) if data_loader else 0
            },
            'history_stack': {
                'current_size': len(history_stack) if history_stack else 0,
                'max_size': history_stack.max_size if history_stack else 0,
                'total_operations': history_stack.total_operations if history_stack else 0
            },
            'rating_tree': {
                'total_songs': rating_tree.total_songs if rating_tree else 0,
                'unique_ratings': rating_tree.unique_ratings if rating_tree else 0,
                'tree_height': rating_tree._get_height(rating_tree.root) if rating_tree else 0
            },
            'lookup_system': {
                'total_songs': lookup_system.total_songs if lookup_system else 0,
                'search_stats': lookup_system.search_stats if lookup_system else {}
            }
        }
        
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Song Management Routes
@app.route('/api/songs')
def get_all_songs():
    """Get all songs with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        all_songs = data_loader.get_all_songs()
        
        # Simple pagination
        start = (page - 1) * per_page
        end = start + per_page
        paginated_songs = all_songs[start:end]
        
        # Convert songs to dictionaries
        songs_data = []
        for song in paginated_songs:
            songs_data.append({
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'duration': getattr(song, 'duration', 0),
                'rating': getattr(song, 'rating', 0),
                'genre': getattr(song, 'genre', 'Unknown'),
                'album': getattr(song, 'album', 'Unknown'),
                'release_year': getattr(song, 'release_year', 0),
                'plays': getattr(song, 'plays', 0)
            })
        
        return jsonify({
            'songs': songs_data,
            'page': page,
            'per_page': per_page,
            'total': len(all_songs),
            'has_next': end < len(all_songs),
            'has_prev': page > 1
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/songs/<int:song_id>')
def get_song(song_id):
    """Get a specific song by ID"""
    try:
        song = data_loader.get_song_by_id(song_id)
        if not song:
            return jsonify({'error': 'Song not found'}), 404
        
        return jsonify({
            'id': song.id,
            'title': song.title,
            'artist': song.artist,
            'duration': getattr(song, 'duration', 0),
            'rating': getattr(song, 'rating', 0),
            'genre': getattr(song, 'genre', 'Unknown'),
            'album': getattr(song, 'album', 'Unknown'),
            'release_year': getattr(song, 'release_year', 0),
            'plays': getattr(song, 'plays', 0)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Search Routes
@app.route('/api/search')
def search_songs():
    """Search songs using the HashMap lookup system"""
    try:
        query = request.args.get('q', '').strip()
        search_type = request.args.get('type', 'auto')
        limit = request.args.get('limit', 10, type=int)
        
        if not query:
            return jsonify({'error': 'Query parameter required'}), 400
        
        results = lookup_system.search(query, search_type=search_type, limit=limit)
        
        # Convert search results to JSON
        search_data = []
        for result in results:
            song = result.song
            search_data.append({
                'song': {
                    'id': song.id,
                    'title': song.title,
                    'artist': song.artist,
                    'duration': getattr(song, 'duration', 0),
                    'rating': getattr(song, 'rating', 0),
                    'genre': getattr(song, 'genre', 'Unknown')
                },
                'relevance_score': result.relevance_score,
                'match_type': result.match_type,
                'matched_field': result.matched_field
            })
        
        return jsonify({
            'query': query,
            'results': search_data,
            'count': len(search_data),
            'search_type': search_type
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# History Stack Routes
@app.route('/api/history')
def get_history():
    """Get recent playback history"""
    try:
        count = request.args.get('count', 10, type=int)
        recent_songs = history_stack.peek_recent(count)
        
        history_data = []
        for song in recent_songs:
            history_data.append({
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'duration': getattr(song, 'duration', 0),
                'rating': getattr(song, 'rating', 0)
            })
        
        return jsonify({
            'history': history_data,
            'count': len(history_data),
            'stack_size': len(history_stack)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/play', methods=['POST'])
def play_song():
    """Add a song to playback history"""
    try:
        data = request.get_json()
        song_id = data.get('song_id')
        
        if not song_id:
            return jsonify({'error': 'song_id required'}), 400
        
        # Find the song
        song = data_loader.get_song_by_id(song_id)
        if not song:
            return jsonify({'error': 'Song not found'}), 404
        
        # Add to history
        success = history_stack.push_played_song(song)
        
        if success:
            return jsonify({
                'message': 'Song added to history',
                'song': {
                    'id': song.id,
                    'title': song.title,
                    'artist': song.artist
                },
                'stack_size': len(history_stack)
            })
        else:
            return jsonify({'error': 'Failed to add song to history'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/undo', methods=['POST'])
def undo_last_play():
    """Undo the last played song"""
    try:
        undone_song = history_stack.undo_last_play()
        
        if undone_song:
            return jsonify({
                'message': 'Last play undone',
                'undone_song': {
                    'id': undone_song.id,
                    'title': undone_song.title,
                    'artist': undone_song.artist
                },
                'stack_size': len(history_stack)
            })
        else:
            return jsonify({'error': 'No songs to undo'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Rating Tree Routes
@app.route('/api/ratings/<float:rating>')
def get_songs_by_rating(rating):
    """Get songs with specific rating"""
    try:
        songs = rating_tree.search_by_rating(rating)
        
        songs_data = []
        for song in songs:
            songs_data.append({
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'duration': getattr(song, 'duration', 0),
                'rating': getattr(song, 'rating', 0),
                'genre': getattr(song, 'genre', 'Unknown')
            })
        
        return jsonify({
            'rating': rating,
            'songs': songs_data,
            'count': len(songs_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ratings/range')
def get_songs_by_rating_range():
    """Get songs within rating range"""
    try:
        min_rating = request.args.get('min', 1.0, type=float)
        max_rating = request.args.get('max', 5.0, type=float)
        
        songs = rating_tree.get_songs_in_rating_range(min_rating, max_rating)
        
        songs_data = []
        for song in songs:
            songs_data.append({
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'rating': getattr(song, 'rating', 0)
            })
        
        return jsonify({
            'min_rating': min_rating,
            'max_rating': max_rating,
            'songs': songs_data,
            'count': len(songs_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/top-rated')
def get_top_rated():
    """Get top-rated songs"""
    try:
        limit = request.args.get('limit', 10, type=int)
        top_songs = rating_tree.get_top_rated_songs(limit)
        
        songs_data = []
        for song in top_songs:
            songs_data.append({
                'id': song.id,
                'title': song.title,
                'artist': song.artist,
                'rating': getattr(song, 'rating', 0),
                'genre': getattr(song, 'genre', 'Unknown')
            })
        
        return jsonify({
            'top_songs': songs_data,
            'count': len(songs_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Analytics Routes
@app.route('/api/analytics/history')
def get_history_analytics():
    """Get comprehensive history analytics"""
    try:
        analytics = history_stack.get_comprehensive_analytics()
        return jsonify(analytics)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/ratings')
def get_rating_analytics():
    """Get comprehensive rating tree analytics"""
    try:
        analytics = rating_tree.get_comprehensive_statistics()
        return jsonify(analytics)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    


@app.route('/api/playback/start', methods=['POST'])
def start_playback():
    """Start playback with skip timer tracking"""
    try:
        data = request.get_json()
        song_id = data.get('song_id')
        
        if not song_id:
            return jsonify({'error': 'song_id required'}), 400
        
        # Get song information
        song = data_loader.get_song_by_id(song_id)
        if not song:
            return jsonify({'error': 'Song not found'}), 404
        
        # Start skip timer session
        duration = getattr(song, 'duration', 180)  # Default 3 minutes
        success = skip_timer.start_song(song_id, song.title, duration)
        
        if success:
            # Also add to history
            history_stack.push_played_song(song)
            
            return jsonify({
                'message': 'Playback started',
                'song': {
                    'id': song.id,
                    'title': song.title,
                    'artist': song.artist,
                    'duration': duration
                },
                'playback_status': skip_timer.get_current_status()
            })
        else:
            return jsonify({'error': 'Failed to start playback'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/status')
def get_playback_status():
    """Get current playback status"""
    try:
        status = skip_timer.get_current_status()
        return jsonify(status)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/update', methods=['POST'])
def update_playback_position():
    """Update current playback position"""
    try:
        data = request.get_json()
        position = data.get('position', 0.0)
        
        success = skip_timer.update_position(position)
        
        if success:
            return jsonify({
                'message': 'Position updated',
                'current_status': skip_timer.get_current_status()
            })
        else:
            return jsonify({'error': 'Failed to update position'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/skip', methods=['POST'])
def attempt_skip():
    """Attempt to skip current song"""
    try:
        result, reason, time_remaining = skip_timer.attempt_skip()
        
        return jsonify({
            'result': result.value,
            'reason': reason,
            'time_remaining': time_remaining,
            'success': result.value == 'success'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/pause', methods=['POST'])
def pause_playback():
    """Pause current playback"""
    try:
        success = skip_timer.pause_playback()
        
        if success:
            return jsonify({
                'message': 'Playback paused',
                'status': skip_timer.get_current_status()
            })
        else:
            return jsonify({'error': 'No active playback to pause'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/resume', methods=['POST'])
def resume_playback():
    """Resume paused playback"""
    try:
        success = skip_timer.resume_playback()
        
        if success:
            return jsonify({
                'message': 'Playback resumed',
                'status': skip_timer.get_current_status()
            })
        else:
            return jsonify({'error': 'No paused playback to resume'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/stop', methods=['POST'])
def stop_playback():
    """Stop current playback"""
    try:
        success = skip_timer.stop_playback()
        
        if success:
            return jsonify({
                'message': 'Playback stopped',
                'status': skip_timer.get_current_status()
            })
        else:
            return jsonify({'error': 'No active playback to stop'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playback/skip-attempts')
def get_skip_attempts():
    """Get skip attempts history"""
    try:
        limit = request.args.get('limit', 20, type=int)
        attempts = skip_timer.get_skip_attempts_history(limit)
        
        return jsonify({
            'skip_attempts': attempts,
            'count': len(attempts)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    

@app.route('/api/analytics/search')
def get_search_analytics():
    """Get search performance metrics"""
    try:
        metrics = lookup_system.get_performance_metrics()
        debug_info = lookup_system.get_debug_info()
        
        return jsonify({
            'performance_metrics': metrics,
            'debug_info': debug_info
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize services
    if initialize_services():
        print("🎵 PlayWise Backend starting...")
        print("📡 API endpoints available at http://localhost:5000/api/")
        print("🌐 Frontend available at http://localhost:5000/")
        
        # Run Flask app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    else:
        print("❌ Failed to initialize services. Exiting.")
        sys.exit(1)