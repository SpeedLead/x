# Post a Tweet via the X API v2

End-to-end Python script that posts a tweet (with optional image) using the X (Twitter) API v2 endpoints.

## Prerequisites

- Python 3.9+
- An X developer account at [developer.x.com](https://developer.x.com)
- An App **inside a Project** (standalone Apps are rejected by v2)

## 1. Configure the App in the Developer Portal

1. Open your App in the developer portal → **Settings** tab.
2. Find **User authentication settings** → click **Set up** (or **Edit**).
3. Under **App permissions**, switch from **Read** to **Read and write**.
   - You'll also need to fill in a Callback URL and Website URL — any valid URL works for local use (e.g. `http://localhost:3000` and `https://example.com`).
4. Save.
5. Go to the **Keys and tokens** tab → under **Access Token and Secret**, click **Regenerate**.
   - This step is mandatory. Tokens are stamped with the permission level at generation time — changing the App permission does **not** upgrade existing tokens.
6. Paste the two new values into `.env` (`X_ACCESS_TOKEN` and `X_ACCESS_SECRET`). API Key/Secret stay the same.

## 2. Set Up the Python Environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Add Your Credentials

Copy the template and fill in the four values from the developer portal:

```bash
cp .env.example .env
# then edit .env in your editor
```

## 4. Download an Image (Optional)

```bash
curl -o article.jpg "https://www.artificialintelligence-news.com/wp-content/uploads/2026/05/geralt-network-6511448-1024x487.jpg"
```

## 5. Compose the Tweet

Write the tweet body to `tweet.txt`. The `<<'EOF'` heredoc preserves apostrophes and special characters verbatim:

```bash
cat > tweet.txt <<'EOF'
JBS Dev's Joe Rose on the 'AI last mile': the next wave isn't better models — it's running them efficiently on laptops, not data centers.

Bonus take: stop waiting for clean data. Modern LLMs already handle the mess.

https://www.artificialintelligence-news.com/news/jbs-dev-on-imperfect-data-and-the-ai-last-mile-from-model-capability-to-cost-sustainability/
EOF
```

> **Note**: `EOF` must appear on its own line with no leading whitespace to close the heredoc.

## 6. Post It

```bash
python post_tweet.py "$(cat tweet.txt)" --media article.jpg
```

Text-only (no image):

```bash
python post_tweet.py "$(cat tweet.txt)"
```

On success the script prints the URL of the posted tweet.

## Project Files

| File | Purpose |
|---|---|
| `post_tweet.py` | Main script — calls `POST /2/media/upload`, `POST /2/tweets`, `GET /2/users/me` |
| `requirements.txt` | Python dependencies (`tweepy`, `python-dotenv`, `requests`, `requests-oauthlib`) |
| `.env.example` | Template for credentials — copy to `.env` and fill in |
| `tweet.txt` | Tweet body (generated in step 5) |
| `article.jpg` | Optional image to attach (downloaded in step 4) |

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `403 ... must use keys from a Twitter developer App that is attached to a Project` | App is standalone, not in a Project | Create a Project, attach the App, then **regenerate** tokens |
| `403 ... not configured with the appropriate oauth1 app permissions` | App is Read-only | Set permissions to Read+Write, then **regenerate** access tokens |
| `Missing env vars: ...` | `.env` not created or incomplete | Copy `.env.example` to `.env` and fill in all four values |
