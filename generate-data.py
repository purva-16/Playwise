#!/usr/bin/env python3
"""
PlayWise Sample Data Generator
Creates diverse music dataset for testing DSA implementations
"""

import json
import random
from datetime import datetime, timedelta

def generate_sample_songs():
    """Generate 100 diverse songs across multiple genres and time periods"""
    
    # Define song data across different genres
    songs_data = {
        "pop": [
            ("Blinding Lights", "The Weeknd", 200, 2019),
            ("Shape of You", "Ed Sheeran", 233, 2017),
            ("Someone Like You", "Adele", 285, 2011),
            ("Uptown Funk", "Mark Ronson ft. Bruno Mars", 270, 2014),
            ("Rolling in the Deep", "Adele", 228, 2010),
            ("Can't Stop the Feeling!", "Justin Timberlake", 236, 2016),
            ("Perfect", "Ed Sheeran", 263, 2017),
            ("Happy", "Pharrell Williams", 232, 2013),
            ("Shake It Off", "Taylor Swift", 219, 2014),
            ("Roar", "Katy Perry", 223, 2013),
            ("Bad Guy", "Billie Eilish", 194, 2019),
            ("Watermelon Sugar", "Harry Styles", 174, 2020),
            ("Levitating", "Dua Lipa", 203, 2020),
            ("Good 4 U", "Olivia Rodrigo", 178, 2021),
            ("As It Was", "Harry Styles", 167, 2022)
        ],
        "rock": [
            ("Bohemian Rhapsody", "Queen", 355, 1975),
            ("Stairway to Heaven", "Led Zeppelin", 482, 1971),
            ("Hotel California", "Eagles", 391, 1976),
            ("Sweet Child O' Mine", "Guns N' Roses", 356, 1987),
            ("Smells Like Teen Spirit", "Nirvana", 301, 1991),
            ("Don't Stop Believin'", "Journey", 251, 1981),
            ("We Will Rock You", "Queen", 122, 1977),
            ("Thunderstruck", "AC/DC", 292, 1990),
            ("Pour Some Sugar on Me", "Def Leppard", 283, 1987),
            ("Living on a Prayer", "Bon Jovi", 249, 1986),
            ("Mr. Brightside", "The Killers", 222, 2004),
            ("Seven Nation Army", "The White Stripes", 231, 2003),
            ("Use Somebody", "Kings of Leon", 231, 2008),
            ("Somebody Told Me", "The Killers", 197, 2004),
            ("Are You Gonna Be My Girl", "Jet", 215, 2003)
        ],
        "hip_hop": [
            ("God's Plan", "Drake", 198, 2018),
            ("Sicko Mode", "Travis Scott", 312, 2018),
            ("Old Town Road", "Lil Nas X ft. Billy Ray Cyrus", 157, 2019),
            ("HUMBLE.", "Kendrick Lamar", 177, 2017),
            ("Lose Yourself", "Eminem", 326, 2002),
            ("In Da Club", "50 Cent", 193, 2003),
            ("Gold Digger", "Kanye West ft. Jamie Foxx", 207, 2005),
            ("Stronger", "Kanye West", 311, 2007),
            ("Not Afraid", "Eminem", 248, 2010),
            ("Hotline Bling", "Drake", 267, 2015),
            ("Bodak Yellow", "Cardi B", 184, 2017),
            ("Rockstar", "Post Malone ft. 21 Savage", 218, 2017),
            ("Sunflower", "Post Malone & Swae Lee", 158, 2018),
            ("WAP", "Cardi B ft. Megan Thee Stallion", 187, 2020),
            ("Industry Baby", "Lil Nas X ft. Jack Harlow", 212, 2021)
        ],
        "country": [
            ("The Dance", "Garth Brooks", 230, 1990),
            ("Friends in Low Places", "Garth Brooks", 259, 1990),
            ("I Will Always Love You", "Dolly Parton", 213, 1974),
            ("Mamas Don't Let Your Babies Grow Up to Be Cowboys", "Waylon Jennings", 212, 1978),
            ("Wagon Wheel", "Darius Rucker", 201, 2013),
            ("Cruise", "Florida Georgia Line", 200, 2012),
            ("Tennessee Whiskey", "Chris Stapleton", 285, 2015),
            ("The Good Ones", "Gabby Barrett", 201, 2020),
            ("Heartbreak Hill", "Tyler Hubbard", 203, 2023),
            ("Anti-Hero", "Taylor Swift", 200, 2022),
            ("Before He Cheats", "Carrie Underwood", 199, 2006),
            ("Need You Now", "Lady Antebellum", 236, 2009),
            ("Body Like a Back Road", "Sam Hunt", 167, 2017),
            ("Star Spangled Banner", "Chris Stapleton", 120, 2017),
            ("Speechless", "Dan + Shay", 204, 2018)
        ],
        "electronic": [
            ("Clarity", "Zedd ft. Foxes", 271, 2012),
            ("Animals", "Martin Garrix", 302, 2013),
            ("Titanium", "David Guetta ft. Sia", 245, 2011),
            ("Wake Me Up", "Avicii", 247, 2013),
            ("Levels", "Avicii", 202, 2011),
            ("Bangarang", "Skrillex", 216, 2011),
            ("Strobe", "Deadmau5", 636, 2009),
            ("One More Time", "Daft Punk", 320, 2000),
            ("Around the World", "Daft Punk", 429, 1997),
            ("Scary Monsters and Nice Sprites", "Skrillex", 276, 2010),
            ("Closer", "The Chainsmokers ft. Halsey", 244, 2016),
            ("Don't Let Me Down", "The Chainsmokers ft. Daya", 208, 2016),
            ("Something Just Like This", "The Chainsmokers & Coldplay", 247, 2017),
            ("Silence", "Marshmello ft. Khalid", 181, 2017),
            ("Happier", "Marshmello ft. Bastille", 214, 2018)
        ],
        "r_and_b": [
            ("Crazy in Love", "Beyoncé ft. Jay-Z", 236, 2003),
            ("No Scrubs", "TLC", 217, 1999),
            ("I Want It That Way", "Backstreet Boys", 213, 1999),
            ("Yeah!", "Usher ft. Lil Jon & Ludacris", 250, 2004),
            ("Since U Been Gone", "Kelly Clarkson", 208, 2004),
            ("Umbrella", "Rihanna ft. Jay-Z", 263, 2007),
            ("Single Ladies", "Beyoncé", 193, 2008),
            ("Love the Way You Lie", "Eminem ft. Rihanna", 263, 2010),
            ("We Found Love", "Rihanna", 215, 2011),
            ("Thinking Out Loud", "Ed Sheeran", 281, 2014),
            ("Work", "Rihanna ft. Drake", 219, 2016),
            ("Formation", "Beyoncé", 205, 2016),
            ("24K Magic", "Bruno Mars", 226, 2016),
            ("That's What I Like", "Bruno Mars", 206, 2017),
            ("Finesse", "Bruno Mars ft. Cardi B", 217, 2016)
        ],
        "classical": [
            ("Symphony No. 9", "Ludwig van Beethoven", 1020, 1824),
            ("The Four Seasons - Spring", "Antonio Vivaldi", 600, 1725),
            ("Canon in D", "Johann Pachelbel", 360, 1680),
            ("Ave Maria", "Franz Schubert", 380, 1825),
            ("Moonlight Sonata", "Ludwig van Beethoven", 900, 1801),
            ("Für Elise", "Ludwig van Beethoven", 180, 1810),
            ("Claire de Lune", "Claude Debussy", 300, 1905),
            ("The Blue Danube", "Johann Strauss II", 540, 1866),
            ("Swan Lake", "Pyotr Ilyich Tchaikovsky", 2400, 1876),
            ("Rhapsody in Blue", "George Gershwin", 960, 1924)
        ]
    }
    
    # Generate song list with IDs and additional metadata
    songs = []
    song_id = 1
    
    for genre, song_list in songs_data.items():
        for title, artist, duration, year in song_list:
            # Calculate days ago for "recently added" feature
            base_date = datetime.now()
            days_ago = random.randint(1, 365)
            added_date = base_date - timedelta(days=days_ago)
            
            song = {
                "id": song_id,
                "title": title,
                "artist": artist,
                "duration": duration,  # in seconds
                "genre": genre.replace("_", " ").title(),
                "release_year": year,
                "rating": round(random.uniform(1.0, 5.0), 1),  # Random rating 1-5
                "plays": random.randint(50, 50000),  # Play count for analytics
                "added_timestamp": added_date.isoformat(),
                "album": f"{title} Album",  # Simplified album names
                "duration_formatted": f"{duration // 60}:{duration % 60:02d}"
            }
            songs.append(song)
            song_id += 1
    
    return songs

def save_songs_to_json(songs, filename="data/sample_songs.json"):
    """Save songs to JSON file with proper formatting"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(songs, f, indent=2, ensure_ascii=False)
        print(f"Successfully created {filename} with {len(songs)} songs")
        return True
    except Exception as e:
        print(f"Error saving songs: {e}")
        return False

def print_dataset_stats(songs):
    """Print statistics about the generated dataset"""
    print("\n Dataset Statistics:")
    print(f"Total Songs: {len(songs)}")
    
    # Genre distribution
    genres = {}
    for song in songs:
        genre = song['genre']
        genres[genre] = genres.get(genre, 0) + 1
    
    print("\nGenre Distribution:")
    for genre, count in sorted(genres.items()):
        print(f"  {genre}: {count} songs")
    
    # Duration statistics
    durations = [song['duration'] for song in songs]
    print(f"\nDuration Range:")
    print(f"  Shortest: {min(durations)} seconds ({min(durations)//60}:{min(durations)%60:02d})")
    print(f"  Longest: {max(durations)} seconds ({max(durations)//60}:{max(durations)%60:02d})")
    print(f"  Average: {sum(durations)//len(durations)} seconds")
    
    # Year range
    years = [song['release_year'] for song in songs]
    print(f"\nRelease Year Range: {min(years)} - {max(years)}")
    
    # Rating distribution
    ratings = [song['rating'] for song in songs]
    print(f"Rating Range: {min(ratings):.1f} - {max(ratings):.1f} stars")

def main():
    """Main function to generate and save sample data"""
    print(" PlayWise Sample Data Generator")
    print("=" * 40)
    
    # Generate songs
    print("Generating diverse song dataset...")
    songs = generate_sample_songs()
    
    # Print statistics
    print_dataset_stats(songs)
    
    # Save to JSON file
    print(f"\nSaving to JSON file...")
    success = save_songs_to_json(songs)
    
    if success:
        print("\nSample data generation complete!")
        print(" File saved as: data/sample_songs.json")
        print("\n Next steps:")
        print("1. Review the generated data")
        print("2. Start implementing your DSA modules")
        print("3. Use this data to test your algorithms")
    else:
        print("\n Failed to generate sample data")

if __name__ == "__main__":
    main()