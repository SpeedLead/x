"""
End-to-end example: post a tweet using the X (Twitter) API v2.

All calls go through v2 endpoints:
    - POST /2/media/upload   (only when --media is provided)
    - POST /2/tweets         (create_tweet)
    - GET  /2/users/me       (get_me, used to build the tweet URL)

Setup:
    1. Create a Project + App at https://developer.x.com.
       The App MUST be inside a Project — v2 rejects standalone-App tokens.
    2. App settings → User authentication → set permissions to Read and Write.
    3. Generate API Key/Secret and Access Token/Secret (OAuth 1.0a User Context).
       Regenerate AFTER changing permissions so the tokens carry write scope.
    4. pip install -r requirements.txt
    5. Copy .env.example to .env and fill in your credentials.
    6. python post_tweet.py "Hello from the X API!"
       python post_tweet.py "With an image" --media path/to/image.jpg
"""

from __future__ import annotations

import argparse
import os
import sys

import requests
import tweepy
from dotenv import load_dotenv
from requests_oauthlib import OAuth1

MEDIA_UPLOAD_URL = "https://api.x.com/2/media/upload"


def _credentials() -> dict[str, str]:
    load_dotenv()
    creds = {
        "X_API_KEY": os.getenv("X_API_KEY"),
        "X_API_SECRET": os.getenv("X_API_SECRET"),
        "X_ACCESS_TOKEN": os.getenv("X_ACCESS_TOKEN"),
        "X_ACCESS_SECRET": os.getenv("X_ACCESS_SECRET"),
    }
    missing = [k for k, v in creds.items() if not v]
    if missing:
        sys.exit(f"Missing env vars: {', '.join(missing)}. See .env.example.")
    return creds  # type: ignore[return-value]


def _client(creds: dict[str, str]) -> tweepy.Client:
    return tweepy.Client(
        consumer_key=creds["X_API_KEY"],
        consumer_secret=creds["X_API_SECRET"],
        access_token=creds["X_ACCESS_TOKEN"],
        access_token_secret=creds["X_ACCESS_SECRET"],
    )


def upload_media(path: str, creds: dict[str, str]) -> str:
    """Upload an image via POST /2/media/upload (v2). Returns media_id."""
    auth = OAuth1(
        creds["X_API_KEY"],
        creds["X_API_SECRET"],
        creds["X_ACCESS_TOKEN"],
        creds["X_ACCESS_SECRET"],
    )
    with open(path, "rb") as f:
        resp = requests.post(
            MEDIA_UPLOAD_URL,
            auth=auth,
            files={"media": f},
            data={"media_category": "tweet_image"},
            timeout=60,
        )
    if not resp.ok:
        raise RuntimeError(f"Media upload failed ({resp.status_code}): {resp.text}")
    body = resp.json()
    # v2 response shape: {"data": {"id": "...", ...}}
    media_id = body.get("data", {}).get("id") or body.get("media_id_string")
    if not media_id:
        raise RuntimeError(f"Unexpected media upload response: {body}")
    return media_id


def post_tweet(text: str, media_path: str | None = None) -> str:
    creds = _credentials()
    client = _client(creds)

    media_ids = [upload_media(media_path, creds)] if media_path else None

    response = client.create_tweet(text=text, media_ids=media_ids)
    tweet_id = response.data["id"]

    me = client.get_me().data
    return f"https://x.com/{me.username}/status/{tweet_id}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Post a tweet via the X API v2.")
    parser.add_argument("text", help="Tweet text (max 280 chars on free tier).")
    parser.add_argument("--media", help="Path to an image file to attach.")
    args = parser.parse_args()

    try:
        url = post_tweet(args.text, args.media)
    except (tweepy.TweepyException, RuntimeError) as e:
        sys.exit(f"X API error: {e}")

    print(f"Posted: {url}")


if __name__ == "__main__":
    main()
