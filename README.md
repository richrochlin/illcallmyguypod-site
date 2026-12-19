# i'll call my guy. podcast site (DRAFT, not published)
Static site for www.illcallmyguypod.com, built from the show's Buzzsprout feed.

- `python3 tools/update.py .` pulls the feed, adds new episodes, matches YouTube videos, fetches artwork, rebuilds every page. Safe to re-run; no changes if nothing is new.
- `python3 tools/build.py .` rebuilds pages from `tools/episodes.json` only (use after editing design or copy).
- `.github/workflows/update-and-deploy` (in update-episodes.yml) runs update.py every 6 hours and on every push, commits any new episode, and deploys to GitHub Pages. One-time setup when the site goes live: Settings > Pages > Source: GitHub Actions.
- Between rebuilds, the home and episodes pages also read the feed in the visitor's browser and show any episode newer than the last build.
- Episodes are matched to YouTube by title from the channel's feed (latest 15 videos). An episode whose YouTube title differs from its podcast title won't match automatically: add its video id as "yt" in tools/episodes.json.
