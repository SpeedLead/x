"""
End-to-end example: post a tweet using the X (Twitter) API v2.

All calls go through v2 endpoints:
    - POST /2/tweets       (create_tweet)
    - GET  /2/users/me     (get_me, used to build the tweet URL)

Setup:
    1. Create a Project + App at https://developer.x.com.
       The App MUST be inside a Project — v2 rejects standalone-App tokens.
    2. App settings → User authentication → set permissions to Read and Write.
    3. Generate API Key/Secret and Access Token/Secret (OAuth 1.0a User Context).
       Regenerate AFTER changing permissions so the tokens carry write scope.
    4. pip install -r requirements.txt
    5. Copy .env.example to .env and fill in your credentials.
    6. python post_tweet.py "Hello from the X API!"
"""

from __future__ import annotations

import argparse
import os
import sys

import tweepy
from dotenv import load_dotenv


def get_client() -> tweepy.Client:
    load_dotenv()

    required = {
        "X_API_KEY": os.getenv("X_API_KEY"),
        "X_API_SECRET": os.getenv("X_API_SECRET"),
        "X_ACCESS_TOKEN": os.getenv("X_ACCESS_TOKEN"),
        "X_ACCESS_SECRET": os.getenv("X_ACCESS_SECRET"),
    }
    missing = [k for k, v in required.items() if not v]
    if missing:
        sys.exit(f"Missing env vars: {', '.join(missing)}. See .env.example.")

    return tweepy.Client(
        consumer_key=required["X_API_KEY"],
        consumer_secret=required["X_API_SECRET"],
        access_token=required["X_ACCESS_TOKEN"],
        access_token_secret=required["X_ACCESS_SECRET"],
    )


def post_tweet(text: str) -> str:
    client = get_client()

    response = client.create_tweet(text=text)
    tweet_id = response.data["id"]

    me = client.get_me().data
    return f"https://x.com/{me.username}/status/{tweet_id}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Post a tweet via the X API v2.")
    parser.add_argument("text", help="The tweet text (max 280 chars on free tier).")
    args = parser.parse_args()

    try:
        url = post_tweet(args.text)
    except tweepy.TweepyException as e:
        sys.exit(f"X API error: {e}")

    print(f"Posted: {url}")


if __name__ == "__main__":
    main()
