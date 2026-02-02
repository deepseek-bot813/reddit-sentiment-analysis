#!/usr/bin/env python3
"""
Reddit Data Extraction Script for r/sgexams

Fetches hot posts and comments from r/sgexams subreddit and exports them
to CSV files for sentiment analysis.
"""

import os
import sys
from datetime import datetime

import pandas as pd
import praw
from dotenv import load_dotenv


def load_config():
    """Load and validate Reddit API credentials from environment variables."""
    load_dotenv()

    required_vars = [
        "REDDIT_CLIENT_ID",
        "REDDIT_CLIENT_SECRET",
        "REDDIT_USER_AGENT",
    ]

    config = {}
    missing = []

    for var in required_vars:
        value = os.getenv(var)
        if not value:
            missing.append(var)
        else:
            config[var] = value

    if missing:
        print(
            f"Error: Missing required environment variables: {', '.join(missing)}")
        print("Please create a .env file with the required credentials.")
        print("See .env.example for the template.")
        sys.exit(1)

    return config


def create_reddit_client(config):
    """Create a read-only Reddit client using PRAW."""
    reddit = praw.Reddit(
        client_id=config["REDDIT_CLIENT_ID"],
        client_secret=config["REDDIT_CLIENT_SECRET"],
        user_agent=config["REDDIT_USER_AGENT"],
    )
    # Ensure read-only mode
    reddit.read_only = True
    return reddit


def extract_post_data(post):
    """Extract relevant fields from a Reddit post for sentiment analysis."""
    return {
        "post_id": post.id,
        "title": post.title,
        "selftext": post.selftext if post.is_self else "",
        "score": post.score,
        "upvote_ratio": post.upvote_ratio,
        "num_comments": post.num_comments,
        "created_utc": post.created_utc,
        "author": str(post.author) if post.author else "[deleted]",
        "link_flair_text": post.link_flair_text or "",
        "is_self": post.is_self,
        "permalink": f"https://reddit.com{post.permalink}",
    }


def extract_comment_data(comment, post_id, depth=0):
    """Extract relevant fields from a Reddit comment for sentiment analysis."""
    return {
        "comment_id": comment.id,
        "post_id": post_id,
        "body": comment.body,
        "score": comment.score,
        "created_utc": comment.created_utc,
        "author": str(comment.author) if comment.author else "[deleted]",
        "parent_id": comment.parent_id,
        # t3_ prefix means parent is a post
        "is_root": comment.parent_id.startswith("t3_"),
        "depth": depth,
    }


def fetch_comments(post, max_comments=100):
    """
    Fetch up to max_comments from a post.

    Handles MoreComments objects by replacing them to get actual comments.
    """
    comments_data = []

    # Replace MoreComments objects to get actual comments
    # limit=0 means replace all MoreComments, but we'll limit by count
    post.comments.replace_more(limit=0)

    # Flatten comment tree and iterate
    all_comments = post.comments.list()

    for comment in all_comments[:max_comments]:
        # Skip MoreComments objects that might remain
        if isinstance(comment, praw.models.MoreComments):
            continue

        # Calculate depth by counting parent chain
        depth = 0
        parent_id = comment.parent_id
        while parent_id.startswith("t1_"):  # t1_ means parent is a comment
            depth += 1
            # Find parent comment to continue chain
            parent_found = False
            for c in all_comments:
                if hasattr(c, 'id') and f"t1_{c.id}" == parent_id:
                    parent_id = c.parent_id
                    parent_found = True
                    break
            if not parent_found:
                break

        comments_data.append(extract_comment_data(comment, post.id, depth))

    return comments_data


def scrape_subreddit(reddit, subreddit_name="sgexams", num_posts=500, comments_per_post=100):
    """
    Scrape posts and comments from a subreddit.

    Args:
        reddit: PRAW Reddit instance
        subreddit_name: Name of the subreddit to scrape
        num_posts: Number of hot posts to fetch
        comments_per_post: Maximum comments to fetch per post

    Returns:
        Tuple of (posts_data, comments_data) lists
    """
    subreddit = reddit.subreddit(subreddit_name)

    posts_data = []
    comments_data = []

    print(f"Fetching {num_posts} hot posts from r/{subreddit_name}...")
    print(
        f"This may take a while as we fetch up to {comments_per_post} comments per post.\n")

    start_time = datetime.now()

    for i, post in enumerate(subreddit.hot(limit=num_posts), 1):
        # Extract post data
        posts_data.append(extract_post_data(post))

        # Extract comments for this post
        post_comments = fetch_comments(post, max_comments=comments_per_post)
        comments_data.extend(post_comments)

        # Progress logging
        if i % 10 == 0 or i == num_posts:
            elapsed = (datetime.now() - start_time).total_seconds()
            rate = i / elapsed if elapsed > 0 else 0
            eta = (num_posts - i) / rate if rate > 0 else 0
            print(f"Progress: {i}/{num_posts} posts processed | "
                  f"Comments collected: {len(comments_data)} | "
                  f"ETA: {eta:.0f}s")

    print(
        f"\nCompleted in {(datetime.now() - start_time).total_seconds():.1f} seconds")

    return posts_data, comments_data


def save_to_csv(posts_data, comments_data, posts_file="posts.csv", comments_file="comments.csv"):
    """Save extracted data to CSV files."""
    # Create DataFrames
    posts_df = pd.DataFrame(posts_data)
    comments_df = pd.DataFrame(comments_data)

    # Convert timestamps to readable format while keeping original
    posts_df["created_datetime"] = pd.to_datetime(
        posts_df["created_utc"], unit="s")
    comments_df["created_datetime"] = pd.to_datetime(
        comments_df["created_utc"], unit="s")

    # Save to CSV
    posts_df.to_csv(posts_file, index=False, encoding="utf-8")
    comments_df.to_csv(comments_file, index=False, encoding="utf-8")

    print("\nData saved successfully:")
    print(f"  - Posts: {posts_file} ({len(posts_df)} rows)")
    print(f"  - Comments: {comments_file} ({len(comments_df)} rows)")

    return posts_df, comments_df


def main():
    """Main entry point for the script."""
    print("=" * 60)
    print("Reddit Data Extraction Script for r/sgexams")
    print("=" * 60 + "\n")

    # Load configuration
    print("Loading configuration...")
    config = load_config()
    print("Configuration loaded successfully.\n")

    # Create Reddit client
    print("Connecting to Reddit API...")
    reddit = create_reddit_client(config)
    print("Connected in read-only mode.\n")

    # Scrape data
    posts_data, comments_data = scrape_subreddit(
        reddit,
        subreddit_name="sgexams",
        num_posts=500,
        comments_per_post=100,
    )

    # Save to CSV
    posts_df, comments_df = save_to_csv(posts_data, comments_data)

    # Print summary statistics
    print("\n" + "=" * 60)
    print("Summary Statistics")
    print("=" * 60)
    print(f"Total posts collected: {len(posts_df)}")
    print(f"Total comments collected: {len(comments_df)}")
    print(f"Average comments per post: {len(comments_df) / len(posts_df):.1f}")
    print(f"Posts with text content: {posts_df['is_self'].sum()}")
    print(f"Unique authors (posts): {posts_df['author'].nunique()}")
    print(f"Unique authors (comments): {comments_df['author'].nunique()}")

    if len(posts_df) > 0:
        print(
            f"\nPost score range: {posts_df['score'].min()} to {posts_df['score'].max()}")
        print(f"Average post score: {posts_df['score'].mean():.1f}")

    if len(comments_df) > 0:
        print(
            f"Comment score range: {comments_df['score'].min()} to {comments_df['score'].max()}")
        print(f"Average comment score: {comments_df['score'].mean():.1f}")

    print("\n" + "=" * 60)
    print("Done! Your data is ready for sentiment analysis.")
    print("=" * 60)


if __name__ == "__main__":
    main()
