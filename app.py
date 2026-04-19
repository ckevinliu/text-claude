import os
import json
import httpx
from bs4 import BeautifulSoup
from flask import Flask, request, jsonify
import anthropic

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def scrape_tweet(url: str) -> str:
    """Fetch tweet content using fxtwitter API."""
    import re
    # Extract tweet ID and username from URL
    match = re.search(r"(?:twitter\.com|x\.com)/(\w+)/status/(\d+)", url)
    if not match:
        return f"Could not parse tweet URL: {url}"
    username, tweet_id = match.groups()
    # Use fxtwitter API which returns JSON
    api_url = f"https://api.fxtwitter.com/{username}/status/{tweet_id}"
    resp = httpx.get(api_url, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    tweet = data.get("tweet", {})
    author = tweet.get("author", {}).get("name", username)
    text = tweet.get("text", "")
    return f"Tweet by {author} (@{username}):\n\n{text}"


def is_twitter_url(url: str) -> bool:
    return "twitter.com/" in url or "x.com/" in url


def scrape_page(url: str) -> str:
    """Fetch a URL and extract readable text content."""
    # Handle Twitter/X links specially
    if is_twitter_url(url):
        return scrape_tweet(url)

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    resp = httpx.get(url, headers=headers, follow_redirects=True, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove script, style, nav, footer
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    # Get title
    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    # Get body text
    text = soup.get_text(separator="\n", strip=True)

    # Truncate to ~4000 chars to stay within token limits
    return f"Page title: {title}\n\n{text[:4000]}"


@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json(force=True)
    url = data.get("url", "")

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    # Scrape the page
    try:
        page_content = scrape_page(url)
    except Exception:
        page_content = f"Could not fetch page. URL: {url}"

    # Call Claude
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        system="You always respond with only valid JSON. No explanations, no markdown.",
        messages=[
            {
                "role": "user",
                "content": (
                    f"Here is the content of a webpage:\n\n{page_content}\n\n"
                    "Extract the title, write a one-sentence summary (max 25 words), "
                    "and pick a category (Tech, Business, Science, Politics, Culture, Finance, Health, Other). "
                    'Respond with ONLY: {"title": "...", "summary": "...", "category": "..."}'
                ),
            }
        ],
    )

    # Parse Claude's response
    try:
        result = json.loads(message.content[0].text)
    except json.JSONDecodeError:
        result = {"title": url, "summary": "Could not parse response", "category": "Other"}

    result["url"] = url
    return jsonify(result)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
