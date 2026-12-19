"""Pulls new episodes from the show's feed, matches them to YouTube, fetches artwork, then rebuilds the site.
Usage: python3 tools/update.py <site-folder>
Safe to run any time: if nothing changed in the feed, the site is rebuilt identically.
Needs: Python 3 with Pillow (pip install pillow). Network: rss.buzzsprout.com, www.youtube.com, i.ytimg.com, storage.buzzsprout.com.
"""
import json, os, re, sys, subprocess, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from io import BytesIO
from PIL import Image

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "episodes.json")
FEED = "https://rss.buzzsprout.com/2289633.rss"
YT_FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCBsXk87X1_aYtawtZEWPdcQ"
NS = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd", "podcast": "https://podcastindex.org/namespace/1.0",
      "atom": "http://www.w3.org/2005/Atom", "media": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "illcallmyguypod-site-updater/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()

def norm(t):
    t = unicodedata.normalize("NFKD", t).replace("’", "'").replace("‘", "'").lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()

def save_img(data_or_img, path, square_ok=True):
    im = data_or_img if isinstance(data_or_img, Image.Image) else Image.open(BytesIO(data_or_img))
    im = im.convert("RGB")
    if abs(im.size[0] - im.size[1]) < 4:  # square artwork: center it on navy at 16:9
        im.thumbnail((450, 450)); bg = Image.new("RGB", (800, 450), (5, 37, 78))
        bg.paste(im, ((800 - im.size[0]) // 2, (450 - im.size[1]) // 2)); im = bg
    else:
        im = im.resize((800, 450), Image.LANCZOS)
    im.save(path, quality=78, optimize=True, progressive=True)

# 1. feed
raw = get(FEED).decode("utf-8")
raw = re.sub(r"<script[^>]*>\s*</script>", "", raw)
root = ET.fromstring(raw.encode("utf-8"))
old = {e["gid"]: e for e in json.load(open(DATA))} if os.path.exists(DATA) else {}
eps = []
for it in root.iter("item"):
    def g(p):
        x = it.find(p, NS); return x.text if x is not None else None
    enc = it.find("enclosure"); img = it.find("itunes:image", NS)
    audio = enc.get("url")
    gid = (g("guid") or "").replace("Buzzsprout-", "") or audio.split("/episodes/")[1].split("-")[0]
    tr = [t.get("url") for t in it.findall("podcast:transcript", NS) if t.get("type") == "text/html"]
    e = dict(old.get(gid, {}))
    e.update(title=g("title"), date=g("pubDate"), season=g("itunes:season") or "0", ep=g("itunes:episode") or "0",
             dur=g("itunes:duration") or "0", audio=audio, type=g("itunes:episodeType"), desc=g("description") or "",
             img=img.get("href") if img is not None else None, gid=gid,
             slug=audio.split("/episodes/")[1].split("-", 1)[1].rsplit(".mp3", 1)[0],
             transcript=tr[0] if tr else None)
    e.setdefault("yt", None)
    eps.append(e)
new = [e for e in eps if e["gid"] not in old]
print(f"feed: {len(eps)} episodes, {len(new)} new")

# 2. YouTube matching for episodes that have no video yet (the channel feed lists the latest 15 uploads)
need = [e for e in eps if not e.get("yt") or not e.get("yt_date")]
if need:
    try:
        src = os.environ.get("YT_FEED_FILE")  # for offline testing only
        yroot = ET.fromstring(open(src, "rb").read() if src else get(YT_FEED))
        vids = [(en.find("yt:videoId", NS).text, en.find("atom:title", NS).text, en.find("atom:published", NS).text) for en in yroot.findall("atom:entry", NS)]
        pub = {v: d for v, _, d in vids}
        for e in need:
            if not e.get("yt"):
                key = norm(e["title"])[:40]
                hit = [v for v, t, _ in vids if norm(t)[:40] == key]
                if len(hit) == 1:
                    e["yt"] = hit[0]; e["_newyt"] = True; print("matched video:", e["title"], hit[0])
            # YouTube's own publish time for the video; left unset (and omitted from the page's video data) when unknown
            if e.get("yt") and not e.get("yt_date") and pub.get(e["yt"]):
                e["yt_date"] = pub[e["yt"]]
    except Exception as ex:
        print("YouTube feed not reachable, skipping video matching:", ex)

# 3. artwork
os.makedirs(os.path.join(OUT, "img", "ep"), exist_ok=True)
for e in eps:
    path = os.path.join(OUT, "img", "ep", e["slug"] + ".jpg")
    if os.path.exists(path) and not e.pop("_newyt", False):
        continue
    done = False
    if e.get("yt"):
        for q in ("maxresdefault", "hqdefault"):
            try: save_img(get(f"https://i.ytimg.com/vi/{e['yt']}/{q}.jpg"), path); done = True; break
            except Exception: pass
    if not done and e.get("img"):
        try: save_img(get(e["img"]), path); done = True
        except Exception: pass
    if not done:
        save_img(Image.open(os.path.join(OUT, "img", "cover.jpg")), path)
    print("artwork:", e["slug"])

json.dump(eps, open(DATA, "w"), indent=1, ensure_ascii=False)
subprocess.run([sys.executable, os.path.join(HERE, "build.py"), OUT], check=True)
