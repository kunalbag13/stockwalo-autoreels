# Stockwalo Uploader: Privacy Policy

Last updated: 16 December 2026

Stockwalo Uploader ("the API Client") is a private, internal tool of **Stockwalo**, an Indian stock-market education creator.
It uploads Stockwalo's own pre-made educational Shorts to Stockwalo's own YouTube channel
([@stockwalo.official](https://www.youtube.com/@stockwalo.official)). It is not offered to any other user.

## YouTube API Services
- The API Client uses the **YouTube API Services**. By using it you agree to be bound by the
  [YouTube Terms of Service](https://www.youtube.com/t/terms).
- **Google Privacy Policy:** [http://www.google.com/policies/privacy](http://www.google.com/policies/privacy)
- Endpoints used: `videos.insert` (upload our video with title, description, tags), `channels.list`
  (confirm which channel is authorised), `channels.update` and `channelBanners.insert` (set our own channel banner).

## What data we access, use and store
- **Accessed:** only the authorised Stockwalo channel's id and title (to confirm the right channel) and the
  ids of the videos we upload ourselves.
- **Used:** to upload our own videos and set our own channel banner. Nothing else.
- **Stored:** the OAuth refresh token of the channel owner, kept only as an encrypted GitHub Actions secret.
  We do not store any YouTube API Data in a database; video ids appear only in the run logs.
- **Shared:** we do not sell, share or disclose any API data to anyone. No ads, no analytics, no cookies:
  the API Client has no web pages and no end users other than the Stockwalo channel owner.

## Revoking access and deleting data
- The channel owner can revoke the API Client's access at any time via the Google security settings page:
  [https://security.google.com/settings/security/permissions](https://security.google.com/settings/security/permissions)
- After revocation, or on request, we delete the stored refresh token within 7 days. GitHub Actions logs
  (which may contain uploaded video ids) are deleted automatically after 90 days or earlier on request.

Use of information received from Google APIs adheres to the
[Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy), including the Limited Use requirements.

## Contact
Via the Stockwalo YouTube channel ([@stockwalo.official](https://www.youtube.com/@stockwalo.official))
or Instagram ([@stockwalo](https://www.instagram.com/stockwalo/)).
