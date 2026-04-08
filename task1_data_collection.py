import requests
import json
import time
import os
from datetime import datetime

def fetch_trend_pulse():
    # Setup headers and category mapping
    headers = {"User-Agent": "TrendPulse/1.0"}
    categories = {
        "technology": ["AI", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
        "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
        "sports": ["nfl", "nba", "fifa", "sport", "game", "team", "player", "league", "championship"],
        "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
        "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"]
    }

    # 1 — Make the API Calls
    try:
        top_ids_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
        response = requests.get(top_ids_url, headers=headers)
        # Get first 500 IDs as requested
        story_ids = response.json()[:500]
    except Exception as e:
        print(f"Failed to fetch top story IDs: {e}")
        return

    collected_stories = []
    # Track count per category to hit the limit of 25 each
    counts = {cat: 0 for cat in categories}
    
    # 2 — Extract the Fields
    print("Starting data collection...")
    
    for category, keywords in categories.items():
        print(f"Processing category: {category}")
        
        for item_id in story_ids:
            # Stop if we already have 25 for this category
            if counts[category] >= 25:
                break
                
            try:
                item_url = f"https://hacker-news.firebaseio.com/v0/item/{item_id}.json"
                story = requests.get(item_url, headers=headers).json()
                
                if not story or 'title' not in story:
                    continue

                title = story.get('title', "")
                title_lower = title.lower()
                
                # Check if any keyword matches the title
                if any(kw in title_lower for kw in keywords):
                    story_data = {
                        "post_id": story.get("id"),
                        "title": title,
                        "category": category,
                        "score": story.get("score", 0),
                        "num_comments": story.get("descendants", 0),
                        "author": story.get("by"),
                        "collected_at": datetime.now().isoformat()
                    }
                    collected_stories.append(story_data)
                    counts[category] += 1
            
            except Exception as e:
                print(f"Skipping ID {item_id} due to error: {e}")
                continue
        
        # Wait 2 seconds between each category loop as required
        time.sleep(2)

    # 3 — Save to a JSON File
    if not os.path.exists('data'):
        os.makedirs('data')

    filename = f"data/trends_{datetime.now().strftime('%Y%m%d')}.json"
    with open(filename, 'w') as f:
        json.dump(collected_stories, f, indent=4)

    print(f"\nSuccess! Collected {len(collected_stories)} total stories.")
    for cat, count in counts.items():
        print(f"- {cat}: {count} stories")
    print(f"Saved to {filename}")

if __name__ == "__main__":
    fetch_trend_pulse()
  Starting data collection...
Processing category: technology
Processing category: worldnews
Processing category: sports
Processing category: science
Processing category: entertainment

Success! Collected 101 total stories.
- technology: 25 stories
- worldnews: 25 stories
- sports: 17 stories
- science: 9 stories
- entertainment: 25 stories
Saved to data/trends_20260408.json
