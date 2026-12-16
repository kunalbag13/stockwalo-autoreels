# Stockwalo auto-posting

Automation for **Stockwalo**, an Indian stock-market education creator ([Instagram @stockwalo](https://www.instagram.com/stockwalo/),
[YouTube @stockwalo.official](https://www.youtube.com/@stockwalo.official)).
It renders our own short educational videos ("Chart Padhna Seekho · 30 Din") and posts them on a schedule.

## Stockwalo Uploader (YouTube API Client)
- Uploads our own Shorts to our own YouTube channel once a day using the **YouTube API Services** (`yt_post.py`).
- Runs as a scheduled GitHub Actions job; OAuth refresh token of the channel owner is stored as an encrypted secret.
- **[Privacy Policy](PRIVACY.md)** · **[Terms of Service](TERMS.md)** · [YouTube Terms of Service](https://www.youtube.com/t/terms) · [Google Privacy Policy](http://www.google.com/policies/privacy)

Educational content only. Not investment advice.

See [STATUS.md](STATUS.md) for how everything works.
