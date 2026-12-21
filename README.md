# i'll call my guy. podcast site
Static site for www.illcallmyguypod.com (live on GitHub Pages), built from the show's Buzzsprout feed.

- `python3 tools/update.py .` pulls the feed, adds new episodes, matches YouTube videos, fetches artwork, rebuilds every page. Safe to re-run; no changes if nothing is new.
- `python3 tools/build.py .` rebuilds pages from `tools/episodes.json` only (use after editing design or copy).
- `.github/workflows/update-and-deploy` (in update-episodes.yml) runs update.py every 6 hours, on every push and on demand, then deploys to GitHub Pages (Source: GitHub Actions). It does not commit: new episodes reach the live site, but tools/episodes.json in the repo only changes when someone commits it.
- `guest.html` is the guest inquiry form. Submitting it opens the visitor's email app addressed to GUEST_EMAIL in tools/build.py; set FORM_ENDPOINT there to use a form service instead.
- Between rebuilds, the home and episodes pages also read the feed in the visitor's browser and show any episode newer than the last build.
- Episodes are matched to YouTube by title from the channel's feed (latest 15 videos). An episode whose YouTube title differs from its podcast title won't match automatically: add its video id as "yt" in tools/episodes.json.
