# Reddit Data Extraction for Sentiment Analysis

A Python script that extracts posts and comments from Reddit's r/sgexams subreddit for sentiment analysis research.

## Purpose

This project is a **personal educational exercise** to learn about:
- Working with APIs (Reddit's Data API via PRAW)
- Data extraction and preprocessing
- Sentiment analysis techniques in Natural Language Processing

## Features

- Fetches hot posts from r/sgexams subreddit
- Extracts comments for each post
- Exports data to CSV format for analysis
- Includes relevant metadata for sentiment analysis (scores, timestamps, etc.)
- Read-only access - no write operations performed

## Output Data

### Posts CSV (`posts.csv`)
| Column | Description |
|--------|-------------|
| `post_id` | Unique Reddit post ID |
| `title` | Post title |
| `selftext` | Post body text |
| `score` | Net upvotes |
| `upvote_ratio` | Ratio of upvotes |
| `num_comments` | Comment count |
| `created_utc` | Unix timestamp |
| `author` | Username |
| `link_flair_text` | Post flair/category |
| `is_self` | Boolean - text post vs link |
| `permalink` | Link to post |
| `created_datetime` | Human-readable timestamp |

### Comments CSV (`comments.csv`)
| Column | Description |
|--------|-------------|
| `comment_id` | Unique Reddit comment ID |
| `post_id` | Foreign key to posts |
| `body` | Comment text |
| `score` | Net upvotes |
| `created_utc` | Unix timestamp |
| `author` | Username |
| `parent_id` | Parent comment/post ID |
| `is_root` | Boolean - top-level comment |
| `depth` | Nesting level in thread |
| `created_datetime` | Human-readable timestamp |

## Setup

### Prerequisites
- Python 3.8+
- Reddit API credentials

### Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/reddit-sentiment-analysis.git
   cd reddit-sentiment-analysis
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file from the template:
   ```bash
   cp .env.example .env
   ```

4. Add your Reddit API credentials to `.env`:
   ```
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_client_secret
   REDDIT_USER_AGENT=python:reddit-sentiment:v1.0 (by /u/your_username)
   ```

### Getting Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app..."
3. Select "script" type
4. Fill in the required fields
5. Note your client ID and client secret

## Usage

```bash
python scrape_reddit.py
```

The script will:
1. Connect to Reddit API (read-only mode)
2. Fetch posts from r/sgexams
3. Extract comments for each post
4. Save data to `posts.csv` and `comments.csv`
5. Display summary statistics

## License

This project is for personal educational purposes only.

## Disclaimer

This tool is intended for personal learning and educational purposes. Users are responsible for complying with Reddit's API Terms of Service and Data API Terms.
