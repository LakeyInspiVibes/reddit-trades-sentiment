"""
Trade-skills sentiment research tool (read-only).

Purpose: collect publicly posted comments from skilled-trades subreddits and
analyze them in aggregate to understand how trade workers describe their careers
(what they value and what they wish were better). Non-commercial internship research.

Behavior on Reddit:
  - Read-only. Authenticates with a registered OAuth token.
  - Reads public posts and their comments from a fixed list of subreddits.
  - Performs NO writes: no posting, commenting, voting, messaging, or moderation.
  - Respects API rate limits and sends a descriptive User-Agent.
  - Stores comment text locally in a CSV for aggregate analysis. No data redistributed.
"""

import csv
import praw

# --- credentials (from your approved Reddit app) ---
CLIENT_ID     = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_SECRET"
USERNAME      = "your_reddit_username"   # used only in the User-Agent label

# Reddit's required User-Agent format: platform:appname:version (by /u/username)
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    user_agent=f"script:trades-sentiment:v1.0 (by /u/{USERNAME})",
)
reddit.read_only = True   # enforce read-only access

SUBREDDITS = ["Trades", "skilledtrades", "Construction", "electricians", "HVAC",
              "Welding", "Plumbing", "Carpentry", "Machinists", "IBEW",
              "BlueCollarWomen", "MechanicAdvice"]

# phrases that sit on top of the "glad to have" and "wish they had" content
TERMS = ["worth it", "wish", "best part", "no one tells you", "love about", "hate"]

seen = set()
rows = []

for sub in SUBREDDITS:
    sr = reddit.subreddit(sub)
    for term in TERMS:
        try:
            for post in sr.search(term, sort="relevance", time_filter="year", limit=5):
                post.comments.replace_more(limit=0)
                for c in post.comments[:8]:
                    body = (c.body or "").strip()
                    if c.id in seen:
                        continue
                    if len(body) < 40 or body in ("[deleted]", "[removed]"):
                        continue
                    seen.add(c.id)
                    rows.append(["Reddit", f"r/{sub}", post.title, body, c.score, "", ""])
        except Exception as e:
            print("skip", sub, term, e)

with open("reddit_sentiment.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["source", "origin", "post_title", "text", "score", "category", "theme"])
    w.writerows(rows)

print(f"Done. Wrote {len(rows)} comments to reddit_sentiment.csv")
