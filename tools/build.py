"""Builds the i'll call my guy. podcast site.
Usage: python3 tools/build.py <site-folder>
Episode data lives in tools/episodes.json (from the show's Buzzsprout feed, matched to YouTube videos).
"""
import json, os, sys, re, html, hashlib
from html.parser import HTMLParser
from datetime import datetime

OUT = sys.argv[1]
DOMAIN = "https://www.illcallmyguypod.com"
SHOW = "i'll call my guy."
TAG = "He's got a guy for that."
DESC = ("Hosted by Rich Rochlin, a lawyer who just loves talking to people. Real conversations, "
        "sometimes about law, sometimes about life, and sometimes just about whatever is on our minds.")
L = {
 "apple": "https://podcasts.apple.com/us/podcast/ill-call-my-guy/id1726245278",
 "spotify": "https://open.spotify.com/show/0lrHHkxoYcLXZ2kOGuJ86W",
 "youtube": "https://www.youtube.com/@illcallmyguy",
 "amazon": "https://music.amazon.com/podcasts/1c9e9256-e346-4c1e-a492-68d9d1df7cdb",
 "instagram": "https://www.instagram.com/callmyguy.pod/",
 "facebook": "https://www.facebook.com/illcallmyguypodcast/",
 "rss": "https://rss.buzzsprout.com/2289633.rss",
 "fanmail": "https://www.buzzsprout.com/2289633/fan_mail/new",
 "firm": "https://www.richrochlinlaw.com/",
}
EMAIL = "team@richrochlinlaw.com"
# Guest inquiry form (guest.html). FORM_ENDPOINT is the form service URL (e.g. "https://formspree.io/f/xxxxxxx");
# the service emails each submission to the inbox set in its own account, so no address is stored here.
# While FORM_ENDPOINT is empty, the form opens the visitor's email app addressed to GUEST_EMAIL
# (the GUEST_EMAIL environment variable at build time, otherwise the show's team address).
FORM_ENDPOINT = os.environ.get("FORM_ENDPOINT", "")
GUEST_EMAIL = os.environ.get("GUEST_EMAIL", "sammy@richrochlinlaw.com")

I = {  # simple inline icons
 "phone": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.2 15.2 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>',
 "apple": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="10" r="3"/><path d="M12 13v8M6.3 15.5a8 8 0 1 1 11.4 0M8.8 13a4.5 4.5 0 1 1 6.4 0"/></svg>',
 "spotify": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M7 9.5c3.5-1 7-.7 10 1M7.5 12.8c3-.8 5.8-.5 8.3.9M8 15.8c2.4-.6 4.6-.4 6.6.7"/></svg>',
 "youtube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>',
 "amazon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l11-2v12"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg>',
 "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor"/></svg>',
 "rss": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16"/><circle cx="5" cy="19" r="1.4" fill="currentColor"/></svg>',
 "facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5H16l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4A21 21 0 0 0 14.3 4C12 4 10.5 5.4 10.5 7.9v2.6H8v3h2.5V21z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
 "play": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="12" cy="12" r="11" opacity=".25"/><path d="M10 8v8l6-4z"/></svg>',
}
PLATS = [("apple","Apple Podcasts","Follow and rate the show"),("spotify","Spotify","Follow for new episodes"),
         ("youtube","YouTube","Watch the full video episodes"),("amazon","Amazon Music","Listen on Alexa and Amazon"),
         ("instagram","Instagram","Clips and behind the scenes"),("facebook","Facebook","Episode news and updates"),("rss","RSS feed","For any podcast app")]

def listen_row(keys=("apple","spotify","youtube","amazon")):
    names = dict((k,n) for k,n,_ in PLATS)
    return '<div class="listen">' + "".join(f'<a href="{L[k]}" rel="noopener">{I[k]}{names[k]}</a>' for k in keys) + '</div>'

# ---------- episodes ----------
E = json.load(open(os.path.join(os.path.dirname(__file__), "episodes.json")))
for e in E:
    d = datetime.strptime(e["date"][5:16], "%d %b %Y")
    e["dt"] = d; e["iso"] = d.strftime("%Y-%m-%d"); e["nice"] = d.strftime("%b %-d, %Y")
    s = int(e["dur"]); e["mins"] = round(s/60); e["isodur"] = f"PT{s//3600}H{(s%3600)//60}M{s%60}S"
    e["url"] = f"episodes/{e['slug']}.html"
    e["img"] = f"img/ep/{e['slug']}.jpg"
    e["s"] = int(e["season"]); e["n"] = int(e["ep"])

class Clean(HTMLParser):
    """Keeps paragraphs, line breaks and links from show notes; drops the standard footer."""
    def __init__(s): super().__init__(); s.o=[]; s.href=None
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=="p": s.o.append("<p>")
        elif t=="br": s.o.append("<br>")
        elif t=="a" and a.get("href","").startswith("http"): s.href=a["href"]; s.o.append(f'<a href="{html.escape(a["href"])}" rel="noopener">')
        elif t in ("strong","b","em","i"): s.o.append(f"<{t}>")
    def handle_endtag(s,t):
        if t=="p": s.o.append("</p>")
        elif t=="a" and s.href: s.o.append("</a>"); s.href=None
        elif t in ("strong","b","em","i"): s.o.append(f"</{t}>")
    def handle_data(s,d): s.o.append(html.escape(d))

def notes(raw):
    raw = re.sub(r'<p><a[^>]*fan_mail[^>]*>Send us Fan Mail</a></p>', '', raw)
    raw = re.split(r'<p>\s*Thanks for listening', raw)[0]
    c = Clean(); c.feed(raw); out = "".join(c.o)
    out = re.sub(r'(<br>\s*)+</p>', '</p>', out)
    out = re.sub(r'<p>\s*(&nbsp;|\s|<br>)*</p>', '', out)
    return out.replace("\u00a0"," ")

def plain(raw, n=180):
    t = re.sub(r"<[^>]+>", " ", notes(raw)); t = html.unescape(re.sub(r"\s+"," ",t)).strip()
    return t if len(t)<=n else t[:n].rsplit(" ",1)[0]+"…"

for e in E:
    e["notes"] = notes(e["desc"]); e["blurb"] = plain(e["desc"], 155)
    e["guest"] = re.split(r"\bwith\b", e["title"])[-1].strip() if " with " in e["title"] else ""

SEASONS = sorted({e["s"] for e in E}, reverse=True)
YEARS = {s: sorted({e["dt"].year for e in E if e["s"]==s}) for s in SEASONS}
def yr(s): y=YEARS[s]; return str(y[0]) if len(y)==1 else f"{y[0]}–{str(y[-1])[2:]}"

CSSV = hashlib.md5(open(os.path.join(OUT,"style.css"),"rb").read()).hexdigest()[:8]
NAV = [("episodes.html","Episodes"),("watch.html","Watch"),("about.html","About"),("listen.html","Listen"),("guest.html","Be a guest")]
MARK = f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.2 15.2 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
SERIES = {"@type":"PodcastSeries","@id":DOMAIN+"/#podcast","name":SHOW,"url":DOMAIN+"/","webFeed":L["rss"],
          "description":DESC,"image":DOMAIN+"/img/cover.jpg","inLanguage":"en-US","author":{"@type":"Person","name":"Rich Rochlin"},
          "sameAs":[L["apple"],L["spotify"],L["youtube"],L["amazon"],L["instagram"],L["facebook"]]}

def page(fn, title, desc, body, schema=(), img="img/share.jpg", depth=0, imgalt=None, ogtype="website", pub=None):
    r = "../"*depth
    canon = DOMAIN + "/" + ("" if fn=="index.html" else fn)
    cur = fn.split("/")[0] if "/" in fn else fn
    nav = "".join(f'<a href="{r}{h}"{" aria-current=\"page\"" if (h==fn or (h=="episodes.html" and cur=="episodes")) else ""}>{t}</a>' for h,t in NAV)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in schema)
    ogimg = DOMAIN + "/" + img
    imgalt = imgalt or f"{SHOW} podcast cover art"
    t, d, ia = html.escape(title), html.escape(desc), html.escape(imgalt)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{"" if fn=="404.html" else f'<link rel="canonical" href="{canon}">'}
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="{SHOW}"><meta property="og:locale" content="en_US"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogimg}"><meta property="og:image:width" content="{"800" if depth else "1200"}"><meta property="og:image:height" content="{"450" if depth else "630"}"><meta property="og:image:alt" content="{ia}">{f'<meta property="article:published_time" content="{pub}">' if pub else ""}
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{ogimg}"><meta name="twitter:image:alt" content="{ia}">
<link rel="icon" href="{r}favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{SHOW}" href="{L['rss']}">
<meta name="theme-color" content="#05254e">
<meta name="robots" content="{"noindex" if fn=="404.html" else "index,follow,max-image-preview:large"}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}style.css?v={CSSV}">
{ld}
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header class="top" id="top"><div class="wrap">
<a class="mark" href="{r}index.html">{MARK}{SHOW}</a>
<nav class="main" id="mainnav" aria-label="Main">{nav}</nav>
<a class="btn" href="{r}listen.html">Listen now</a>
<button class="menu" aria-expanded="false" aria-controls="mainnav" aria-label="Menu"><i></i><i></i><i></i></button>
</div></header>
<main id="content">
{body.replace("{R}", r)}
</main>
<footer><div class="wrap">
<div><a class="mark" href="{r}index.html">{MARK}{SHOW}</a><p>{TAG} {DESC}</p></div>
<div><h2 class="fh">The show</h2><a href="{r}episodes.html">All episodes</a><a href="{r}watch.html">Watch on YouTube</a><a href="{r}about.html">About the show</a><a href="{r}listen.html">Listen and follow</a><a href="{r}guest.html">Suggest a guest</a><a href="{L['fanmail']}" rel="noopener">Send fan mail</a></div>
<div><h2 class="fh">Follow</h2><a href="{L['apple']}" rel="noopener">Apple Podcasts</a><a href="{L['spotify']}" rel="noopener">Spotify</a><a href="{L['youtube']}" rel="noopener">YouTube</a><a href="{L['amazon']}" rel="noopener">Amazon Music</a><a href="{L['instagram']}" rel="noopener">Instagram</a><a href="{L['facebook']}" rel="noopener">Facebook</a></div>
<p class="legal">© {datetime.now().year} {SHOW} A Rich Rochlin podcast, produced by <a href="{L['firm']}">Rich Rochlin Law Group, LLC</a>. Conversations on the show are for general interest and are not legal advice; listening does not create an attorney-client relationship.</p>
</div></footer>
<script>{{const h=document.getElementById('top'),b=h.querySelector('.menu');b.addEventListener('click',()=>{{const o=h.classList.toggle('open');b.setAttribute('aria-expanded',o)}});
for(const a of document.querySelectorAll('a.thumb[data-yt]'))a.addEventListener('click',ev=>{{if(self!==top)return;ev.preventDefault();a.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+a.dataset.yt+'?autoplay=1" title="'+a.dataset.t+'" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';a.removeAttribute('href')}});}}</script>
{"<script>"+EXTRA_JS+"</script>" if fn=="episodes.html" else ""}
{"<script>"+LIVE_JS.replace("__KNOWN__", json.dumps([e["gid"] for e in E])).replace("__FEED__", L["rss"])+"</script>" if fn in ("index.html","episodes.html") else ""}
</body>
</html>'''
    path = os.path.join(OUT, fn); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)

EXTRA_JS = """{const q=document.getElementById('q'),chips=[...document.querySelectorAll('.chip')],none=document.querySelector('.empty');let s='all';
function run(){const t=q.value.trim().toLowerCase();let shown=0;for(const sec of document.querySelectorAll('.season')){let n=0;const on=s==='all'||sec.dataset.s===s;for(const c of sec.querySelectorAll('.card')){const v=on&&(!t||c.dataset.k.includes(t));c.hidden=!v;if(v)n++}sec.hidden=!n;shown+=n}none.style.display=shown?'none':'block'}
for(const c of chips)c.addEventListener('click',()=>{s=c.dataset.s;chips.forEach(x=>x.setAttribute('aria-pressed',x===c));run()});q.addEventListener('input',run)}"""

LIVE_JS = r"""{
/* Shows episodes released after the last site build, straight from the podcast feed. */
const known=new Set(__KNOWN__),$=i=>document.getElementById(i);
const el=(t,c,txt)=>{const n=document.createElement(t);if(c)n.className=c;if(txt!=null)n.textContent=txt;return n};
fetch("__FEED__",{cache:"no-cache"}).then(r=>r.ok?r.text():Promise.reject(r.status)).then(t=>{
 const d=new DOMParser().parseFromString(t,"text/xml"),IT="http://www.itunes.com/dtds/podcast-1.0.dtd";
 const tag=(i,n,ns)=>{const x=ns?i.getElementsByTagNameNS(ns,n)[0]:i.getElementsByTagName(n)[0];return x?x.textContent.trim():""};
 const fresh=[...d.getElementsByTagName("item")].map(i=>{const g=tag(i,"guid").replace("Buzzsprout-","");const enc=i.getElementsByTagName("enclosure")[0];
  const dt=new Date(tag(i,"pubDate"));const desc=new DOMParser().parseFromString(tag(i,"description"),"text/html").body.textContent.replace(/^\s*Send us Fan Mail\s*/,"").split("Thanks for listening")[0].trim();
  return {g,title:tag(i,"title"),s:tag(i,"season",IT),n:tag(i,"episode",IT),mins:Math.round((+tag(i,"duration",IT)||0)/60),
   nice:isNaN(dt)?"":dt.toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"}),audio:enc?enc.getAttribute("url"):"",
   blurb:desc.length>155?desc.slice(0,155).replace(/\s+\S*$/,"")+"…":desc,url:"https://www.buzzsprout.com/2289633/episodes/"+g}}).filter(x=>x.g&&!known.has(x.g)&&/^https:\/\//.test(x.audio));
 if(!fresh.length)return;
 const root=document.querySelector('link[rel="apple-touch-icon"]').getAttribute("href").replace("apple-touch-icon.png","");
 const meta=x=>(x.s?"Season "+x.s+" · ":"")+(x.n?"Episode "+x.n+" · ":"")+x.nice+(x.mins?" · "+x.mins+" min":"");
 const mk=x=>{const a=el("a","card");a.href=x.url;a.rel="noopener";a.dataset.k=(x.title+" "+x.blurb).toLowerCase();const th=el("div","thumb");const im=el("img");im.src=root+"img/cover-wide.jpg";im.alt="";th.append(im);
  const w=el("div");w.append(el("p","meta","New · "+meta(x)),el("h3","",x.title));a.append(th,w);return a};
 const L=fresh[0];
 if($("lt-title")){$("lt-title").textContent=L.title;$("lt-meta").textContent=meta(L);$("lt-blurb").textContent=L.blurb;$("lt-audio").src=L.audio;$("lt-notes").href=L.url;
  const th=el("a","thumb");th.href=L.url;th.rel="noopener";const im=el("img");im.src=root+"img/cover-wide.jpg";im.alt=L.title;th.append(im);$("lt-thumb").replaceChildren(th);
  const g=$("recent");for(const x of fresh.slice(1).reverse())g.prepend(mk(x));}
 if($("ep-count")){$("ep-count").textContent=known.size+fresh.length;
  for(const x of fresh.slice().reverse()){let sec=document.querySelector('.season[data-s="'+CSS.escape(x.s)+'"]');
   if(!sec){sec=el("section","season");sec.dataset.s=x.s;const h=el("h2","","Season "+x.s+" ");h.append(el("small","","New"));sec.append(h,el("div","grid"));document.querySelector(".season").before(sec)}
   sec.querySelector(".grid").prepend(mk(x))}}
}).catch(()=>{})}"""

def thumb(e, r="{R}", big=False):
    t = html.escape(e["title"])
    if e.get("yt"):
        return f'<a class="thumb" href="https://www.youtube.com/watch?v={e["yt"]}" data-yt="{e["yt"]}" data-t="{t}" rel="noopener"><img src="{r}{e["img"]}" alt="{t}" width="800" height="450" loading="{"eager" if big else "lazy"}"><span class="play">{I["play"]}Watch on YouTube</span></a>'
    return f'<div class="thumb"><img src="{r}{e["img"]}" alt="{t}" width="800" height="450" loading="lazy"></div>'

def card(e):
    t = html.escape(e["title"]); k = html.escape((e["title"]+" "+e["blurb"]).lower())
    return f'''<a class="card" href="{{R}}{e["url"]}" data-k="{k}"><div class="thumb"><img src="{{R}}{e["img"]}" alt="" width="800" height="450" loading="lazy"></div>
<div><p class="meta">Season {e["s"]} · Episode {e["n"]} · {e["nice"]} · {e["mins"]} min</p><h3>{t}</h3></div></a>'''

def ep_title(e):
    """Search titles: keep the episode's own title; add the show name only when it fits in about 65 characters."""
    full = f'{e["title"]} | {SHOW}'
    return full if len(full) <= 65 else e["title"]

def ep_schema(e):
    x = {"@context":"https://schema.org","@type":"PodcastEpisode","url":DOMAIN+"/"+e["url"],"name":e["title"],
         "datePublished":e["iso"],"description":e["blurb"],"episodeNumber":e["n"],"inLanguage":"en-US",
         "partOfSeason":{"@type":"PodcastSeason","seasonNumber":e["s"]},"partOfSeries":{"@id":DOMAIN+"/#podcast"},
         "associatedMedia":{"@type":"AudioObject","contentUrl":e["audio"],"encodingFormat":"audio/mpeg","duration":e["isodur"]},"image":DOMAIN+"/"+e["img"]}
    if e.get("yt"):
        # uploadDate is YouTube's own date for the video (tools/update.py records it); omitted when not verified
        v = {"@type":"VideoObject","name":e["title"],"embedUrl":"https://www.youtube.com/embed/"+e["yt"],"url":"https://www.youtube.com/watch?v="+e["yt"],"thumbnailUrl":DOMAIN+"/"+e["img"],"description":e["blurb"]}
        if e.get("yt_date"): v["uploadDate"] = e["yt_date"]
        x["video"] = v
    return x

latest = E[0]
FEATURED = [("Unlocking What","Shaping the future of education with Dr. Miguel Cardona."),
            ("The Greatest Trick","Brian Miller, the magician turned human connection expert."),
            ("The Young & The Wise","The season 1 finale: Rich, Rex and Ruby. One of Rich's favorites.")]
FE = [(next(e for e in E if e["title"].startswith(k)), d) for k,d in FEATURED]
WHY = ["I started this podcast because I love people. That passion led me to leave my partnership and build my own family law practice, and it continues to drive me today.",
       "Every guest who joins the podcast teaches me something new, and I thrive on exploring what makes people who they are. I enjoy diving into conversations that others might shy away from because I believe growth happens when we embrace discomfort.",
       "This podcast is a space to have real, meaningful discussions that remind us all of our shared humanity."]

# ---------- home ----------
home = f'''<section class="hero"><div class="wrap">
<div><p class="eyebrow">{SHOW} · A Rich Rochlin podcast</p><h1>{TAG}</h1>
<p class="lead">{DESC} No scripts, no fluff, just good conversations.</p>
<div class="actions"><a class="btn" href="#latest">{I["play"]}Play the latest episode</a><a class="btn line" href="episodes.html">Browse all {len(E)} episodes</a></div>
{listen_row(("apple","spotify","youtube","amazon","instagram"))}</div>
<div class="art"><img src="img/cover.jpg" alt="i'll call my guy. podcast cover art: a sky-blue telephone handset on navy" width="900" height="900" fetchpriority="high"></div>
</div></section>
<section class="stats" aria-label="The show in numbers"><div class="wrap">
<div><b>{len(E)}</b><span>episodes</span></div><div><b>{len(SEASONS)}</b><span>seasons</span></div>
<div><b>{min(e["dt"] for e in E).year}</b><span>first episode</span></div><div><b>{sum(1 for e in E if e.get("yt"))}</b><span>episodes on YouTube</span></div>
</div></section>
<section class="band" id="latest"><div class="wrap latest">
<div id="lt-thumb">{thumb(latest, "", True)}</div>
<div><p class="eyebrow" style="color:var(--sky2)">Latest episode</p><p class="meta" id="lt-meta">Season {latest["s"]} · Episode {latest["n"]} · {latest["nice"]} · {latest["mins"]} min</p>
<h2 style="font-size:clamp(28px,3.2vw,40px)" id="lt-title">{html.escape(latest["title"])}</h2><p class="muted" id="lt-blurb">{html.escape(latest["blurb"])}</p>
<audio id="lt-audio" controls preload="none" src="{latest["audio"]}" aria-label="Play {html.escape(latest["title"])}"></audio>
<div class="actions"><a class="btn line" id="lt-notes" href="{latest["url"]}">Show notes</a></div></div>
</div></section>
<section class="band mist"><div class="wrap">
<div class="head-row"><div><p class="eyebrow">New and recent</p><h2>Recent conversations</h2></div><a class="btn line" href="episodes.html">All episodes</a></div>
<div class="grid" id="recent">{"".join(card(e) for e in E[1:7])}</div>
</div></section>
<section class="band"><div class="wrap story">
<img src="img/recording.jpg" alt="Rich Rochlin and a guest laughing while recording an episode outdoors" width="504" height="504" loading="lazy">
<div><p class="eyebrow" style="color:var(--sky2)">Why the show exists</p><h2>In Rich's words</h2>
<blockquote>{"".join(f"<p>{p}</p>" for p in WHY)}<p class="sig">Rich Rochlin, host</p></blockquote>
<a class="btn line" href="about.html">About the show</a></div>
</div></section>
<section class="band navy"><div class="wrap">
<div class="head-row"><div><p class="eyebrow">Featured</p><h2>Start with these</h2></div></div>
<div class="feat">{"".join(f'<a href="{e["url"]}"><div class="thumb"><img src="{e["img"]}" alt="" width="800" height="450" loading="lazy"></div><div class="t"><p class="meta">Season {e["s"]} · {e["nice"]}</p><h3>{html.escape(e["title"])}</h3><p>{d}</p></div></a>' for e,d in FE)}</div>
</div></section>
<section class="band"><div class="wrap yt">
<div><p class="eyebrow" style="color:var(--sky2)">Watch</p><h2>Watch the conversations</h2><p class="muted">Full episodes are on the show's YouTube channel, @illcallmyguy. Watch there, or right here on each episode's page.</p>
<div class="actions"><a class="btn" href="{L["youtube"]}" rel="noopener">{I["youtube"]}Subscribe on YouTube</a><a class="btn line" href="watch.html">Watch here</a></div></div>
<div class="strip">{"".join(f'<a href="{e["url"]}"><img src="{e["img"]}" alt="{html.escape(e["title"])}" width="800" height="450" loading="lazy"></a>' for e in [x for x in E if x.get("yt")][7:13])}</div>
</div></section>
<section class="band mist"><div class="wrap">
<div class="head-row"><div><p class="eyebrow">Listen</p><h2>Follow wherever you listen</h2></div><a class="btn line" href="listen.html">All the ways to listen</a></div>
<div class="plats">{"".join(f'<a class="plat" href="{L[k]}" rel="noopener">{I[k]}<div><b>{n}</b><span>{d}</span></div></a>' for k,n,d in PLATS if k!="rss")}</div>
</div></section>'''
page("index.html", f"{SHOW} | A podcast hosted by Rich Rochlin", f"{TAG} Real conversations with Rich Rochlin, sometimes about law, sometimes about life. {len(E)} episodes on audio and video.", home,
     [{"@context":"https://schema.org", **SERIES}, {"@context":"https://schema.org","@type":"WebSite","@id":DOMAIN+"/#website","name":SHOW,"url":DOMAIN+"/","inLanguage":"en-US","publisher":{"@id":DOMAIN+"/#podcast"}}], "img/share.jpg")

# ---------- episodes ----------
chips = '<button class="chip" data-s="all" aria-pressed="true">All seasons</button>' + "".join(f'<button class="chip" data-s="{s}" aria-pressed="false">Season {s}</button>' for s in SEASONS)
secs = "".join(f'<section class="season" data-s="{s}"><h2>Season {s} <small>{yr(s)} · {sum(1 for e in E if e["s"]==s)} episodes</small></h2><div class="grid">{"".join(card(e) for e in E if e["s"]==s)}</div></section>' for s in SEASONS)
page("episodes.html", f"All episodes | {SHOW}", f"Every episode of {SHOW}, the Rich Rochlin podcast: {len(E)} conversations across {len(SEASONS)} seasons, with audio, video and show notes.",
 f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> / Episodes</nav><h1>All <span id="ep-count">{len(E)}</span> episodes</h1><p class="lead">Chefs, judges, journalists, coaches, founders and neighbors. Pick a season or search by guest or topic.</p></div></section>
<section class="band" style="padding-top:40px"><div class="wrap"><div class="tools">{chips}<input class="search" id="q" type="search" placeholder="Search guests and topics" aria-label="Search episodes"></div>
<p class="empty">No episodes match that search.</p>{secs}</div></section>''',
 [{"@context":"https://schema.org", **SERIES}])

# ---------- watch ----------
V = [e for e in E if e.get("yt")]
page("watch.html", f"Watch on YouTube | {SHOW}", f"Watch {len(V)} full video episodes of {SHOW} from the show's YouTube channel, @illcallmyguy.",
 f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> / Watch</nav><h1>Watch the conversations</h1><p class="lead">{len(V)} full episodes are on the show's YouTube channel, @illcallmyguy. Tap any video to play it here.</p><div class="actions" style="margin-top:24px"><a class="btn" href="{L["youtube"]}" rel="noopener">{I["youtube"]}Subscribe on YouTube</a></div></div></section>
<section class="band" style="padding-top:48px"><div class="wrap"><div class="grid">{"".join(f'<div class="card">{thumb(e)}<a href="{{R}}{e["url"]}" style="text-decoration:none"><p class="meta">Season {e["s"]} · {e["nice"]}</p><h2 class="h3">{html.escape(e["title"])}</h2></a></div>' for e in V)}</div></div></section>''')

# ---------- episode pages ----------
for i,e in enumerate(E):
    newer = E[i-1] if i>0 else None; older = E[i+1] if i+1<len(E) else None
    pn = '<nav class="pn" aria-label="More episodes">' + (f'<a href="../{older["url"]}">Previous episode<b>{html.escape(older["title"])}</b></a>' if older else '<span></span>') + (f'<a class="nx" href="../{newer["url"]}">Next episode<b>{html.escape(newer["title"])}</b></a>' if newer else '') + '</nav>'
    player = f'''<div class="box player"><h2>Listen to this episode</h2><audio controls preload="none" src="{e["audio"]}" aria-label="Play {html.escape(e["title"])}"></audio>
<div class="actions">{f'<a class="btn line" href="https://www.youtube.com/watch?v={e["yt"]}" rel="noopener">{I["youtube"]}YouTube</a>' if e.get("yt") else ''}{f'<a class="btn line" href="{e["transcript"]}" rel="noopener">Transcript</a>' if e.get("transcript") else ''}</div></div>'''
    side = f'''<aside class="side"><div class="box"><h2>Follow the show</h2>{listen_row(("apple","spotify","youtube","amazon","instagram","facebook"))}</div>
<div class="box"><h2>Say hello</h2><p class="muted" style="margin:0 0 12px">Thoughts on this one, or know someone Rich should talk to?</p><div class="actions"><a class="btn line" href="{{R}}guest.html">Suggest a guest</a><a class="btn line" href="{L["fanmail"]}" rel="noopener">Send fan mail</a></div></div></aside>'''
    body = f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="{{R}}index.html">Home</a> / <a href="{{R}}episodes.html">Episodes</a> / Season {e["s"]}</nav>
<p class="meta">Season {e["s"]} · Episode {e["n"]} · {e["nice"]} · {e["mins"]} min</p><h1>{html.escape(e["title"])}</h1></div></section>
<section class="band" style="padding-top:40px"><div class="wrap ep"><div>{thumb(e, "{R}", True)}{player}<div class="notes" style="margin-top:28px">{e["notes"]}</div>{pn}</div>{side}</div></section>'''
    page(e["url"], ep_title(e), e["blurb"], body, [ep_schema(e),
         {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":DOMAIN+"/"},{"@type":"ListItem","position":2,"name":"Episodes","item":DOMAIN+"/episodes.html"},{"@type":"ListItem","position":3,"name":e["title"],"item":DOMAIN+"/"+e["url"]}]}],
         e["img"], depth=1, imgalt=e["title"], ogtype="article", pub=e["iso"])

# ---------- about ----------
page("about.html", f"About the show | {SHOW}", f"About {SHOW}, the conversation podcast hosted by Connecticut family lawyer Rich Rochlin.",
 f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> / About</nav><h1>{TAG}</h1><p class="lead">{DESC}</p></div></section>
<section class="band"><div class="wrap story">
<img src="img/recording.jpg" alt="Rich Rochlin recording an episode with a guest" width="504" height="504" loading="lazy">
<div><p class="eyebrow" style="color:var(--sky2)">The show</p><h2>Real conversations</h2>
<p>This podcast is all about real conversations, sometimes about law, sometimes about life, and sometimes just about whatever is on our minds. Rich sits down with guests to share stories, ideas, and perspectives that make you think, laugh, or see things in a new way.</p>
<p>Over the years, Rich has had the chance to sit down with bestselling authors and nationally recognized leaders, entrepreneurs, attorneys, chefs, and people doing meaningful things in their communities. No two conversations are alike. Some make you laugh, some make you think, and others leave you looking at something a little differently.</p>
<p>The show launched in January {min(e["dt"] for e in E).year} and has now run {len(SEASONS)} seasons and {len(E)} episodes.</p></div></div></section>
<section class="band mist"><div class="wrap host">
<img src="img/rich.jpg" alt="Rich Rochlin, host of i'll call my guy." width="800" height="1000" loading="lazy">
<div><p class="eyebrow">Your host</p><h2>Rich Rochlin</h2>
<blockquote>{"".join(f"<p>{p}</p>" for p in WHY)}</blockquote>
<p class="muted" style="margin-top:18px">By day, Rich is a Connecticut family lawyer and the founder of <a href="{L["firm"]}">Rich Rochlin Law Group</a> in West Hartford. Read <a href="https://www.richrochlinlaw.com/attorneys/rich-rochlin/">Rich's attorney bio</a> on the firm's website.</p>
<p class="muted">“One of my favorite episodes will always be the one with my kids, Rex and Ruby. That one was special for obvious reasons.”</p>
<div class="actions"><a class="btn" href="{FE[2][0]["url"]}">Hear Rex and Ruby</a><a class="btn line" href="episodes.html">All episodes</a></div></div></div></section>''',
 [{"@context":"https://schema.org", **SERIES}])

# ---------- listen ----------
page("listen.html", f"Listen and follow | {SHOW}", f"Listen to {SHOW} on Apple Podcasts, Spotify, YouTube, Amazon Music or any podcast app, and follow on Instagram.",
 f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> / Listen</nav><h1>Listen and follow</h1><p class="lead">New episodes land on every major platform. Follow in your favorite app so you never miss one.</p></div></section>
<section class="band mist"><div class="wrap"><div class="plats">{"".join(f'<a class="plat" href="{L[k]}" rel="noopener">{I[k]}<div><b>{n}</b><span>{d}</span></div></a>' for k,n,d in PLATS if k!="rss")}</div>
<div class="rss"><span>Use another app? Paste this feed:</span><code id="feed">{L["rss"]}</code><button type="button" id="copy">Copy</button></div></div></section>
<section class="band"><div class="wrap story">
<div><p class="eyebrow" style="color:var(--sky2)">Get in touch</p><h2>Say hello to the show</h2>
<p>Have a thought on an episode, a question for Rich, or someone he should sit down with? Send fan mail through the show's podcast host, or email the team.</p>
<div class="actions"><a class="btn" href="{L["fanmail"]}" rel="noopener">{I["mail"]}Send fan mail</a><a class="btn line" href="mailto:{EMAIL}">{EMAIL}</a></div></div>
<img src="img/cover.jpg" alt="i'll call my guy. cover art" width="900" height="900" loading="lazy" style="width:100%;max-width:380px;border-radius:18px">
</div></section>
<script>{{const b=document.getElementById('copy');b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById('feed').textContent);b.textContent='Copied'}}catch(e){{b.textContent='Select and copy the link'}}}})}}</script>''')

# ---------- guest inquiries ----------
GUEST_JS = r"""{
const f=document.getElementById('gform'),st=document.getElementById('gstatus'),btn=f.querySelector('button[type=submit]');
const END="__END__",TO="__TO__";
const show=(m,ok)=>{st.textContent=m;st.className='fstatus '+(ok?'ok':'err');st.hidden=false;st.focus()};
for(const r of f.querySelectorAll('input[name=suggesting]'))r.addEventListener('change',()=>{
 const self=f.suggesting.value==='Myself';document.getElementById('who').hidden=self;f.guest_name.required=!self});
f.addEventListener('submit',async ev=>{
 ev.preventDefault();if(f._gotcha.value)return;
 if(!f.checkValidity()){f.reportValidity();return}
 const d=new FormData(f);d.delete('_gotcha');
 if(f.suggesting.value==='Myself')d.set('guest_name',d.get('name'));
 d.set('_subject','Guest inquiry: '+d.get('guest_name')+' (via illcallmyguypod.com)');d.set('_replyto',d.get('email'));
 if(!END){
  const lines=[...d.entries()].filter(([k,v])=>!k.startsWith('_')&&String(v).trim()).map(([k,v])=>k.replace(/_/g,' ').replace(/^./,c=>c.toUpperCase())+': '+v);
  location.href='mailto:'+TO+'?subject='+encodeURIComponent(d.get('_subject'))+'&body='+encodeURIComponent(lines.join('\n\n'));
  show('Your email app should open with your inquiry filled in. Just hit send.',true);return}
 btn.disabled=true;btn.textContent='Sending…';
 try{const r=await fetch(END,{method:'POST',body:d,headers:{Accept:'application/json'}});
  if(!r.ok)throw r.status;f.reset();document.getElementById('who').hidden=false;
  show("Thanks! Your inquiry is in. If it's a fit, someone from the show will be in touch.",true)}
 catch(e){show('Sorry, that didn’t go through. Please try again, or email '+TO+'.',false)}
 finally{btn.disabled=false;btn.textContent='Send inquiry'}
})}"""
GUEST_FORM = f'''<form id="gform" class="gform" action="{html.escape(FORM_ENDPOINT) or "mailto:"+GUEST_EMAIL}" method="post" novalidate>
<fieldset><legend>Who are you suggesting?</legend>
<div class="seg"><label><input type="radio" name="suggesting" value="Someone else" checked> Someone else</label><label><input type="radio" name="suggesting" value="Myself"> Myself</label></div></fieldset>
<fieldset><legend>Your info</legend>
<div class="row2"><label>Your name<input name="name" autocomplete="name" required></label>
<label>Your email<input type="email" name="email" autocomplete="email" required></label></div>
<label>Phone <span class="opt">(optional)</span><input type="tel" name="phone" autocomplete="tel"></label></fieldset>
<fieldset id="who"><legend>About the guest</legend>
<div class="row2"><label>Guest's name<input name="guest_name" required></label>
<label>How you know them <span class="opt">(optional)</span><input name="relationship" placeholder="Friend, colleague, client…"></label></div></fieldset>
<fieldset><legend>The conversation</legend>
<label>What they do<input name="what_they_do" placeholder="Chef, coach, founder, judge, neighbor…" required></label>
<label>Why they'd make a great conversation<textarea name="why" rows="6" placeholder="Their story, what they're known for, topics Rich could dig into…" required></textarea></label>
<label>Links <span class="opt">(optional)</span><input name="links" placeholder="Website, Instagram, LinkedIn, past interviews"></label>
<label>How did you hear about the show? <span class="opt">(optional)</span><input name="heard_from"></label></fieldset>
<label class="hp" aria-hidden="true">Leave this empty<input name="_gotcha" tabindex="-1" autocomplete="off"></label>
<button class="btn" type="submit">Send inquiry</button>
<p class="fstatus" id="gstatus" role="status" tabindex="-1" hidden></p>
</form>'''
page("guest.html", f"Be a guest or suggest one | {SHOW}", f"Know someone Rich Rochlin should talk to, or want to be on {SHOW} yourself? Send a guest inquiry to the show.",
 f'''<section class="pagehead"><div class="wrap"><nav class="crumbs"><a href="index.html">Home</a> / Be a guest</nav><h1>Know a guy? Tell us.</h1><p class="lead">Rich loves talking to people with a story. Suggest someone he should sit down with, or pitch yourself. Every inquiry gets read.</p></div></section>
<section class="band mist" style="padding-top:48px"><div class="wrap guest">
{GUEST_FORM}
<aside class="side"><div class="box"><h2>Prefer to email?</h2><p class="muted" style="margin:0 0 12px">Send your guest idea straight to the show.</p><a class="btn line" href="mailto:{GUEST_EMAIL}?subject=Guest%20inquiry">{I["mail"]}{GUEST_EMAIL}</a></div>
<div class="box"><h2>What makes a great guest</h2><p class="muted" style="margin:0">Past guests include chefs, judges, journalists, coaches, founders and neighbors. No two conversations are alike, so there's no type. Just someone with a story worth hearing.</p></div>
<div class="box"><h2>Hear the vibe first</h2><p class="muted" style="margin:0 0 12px">Not sure what the show sounds like? Start with a favorite.</p><a class="btn line" href="{FE[1][0]["url"]}">Listen to an episode</a></div>
<div class="box"><h2>Just a quick note?</h2><p class="muted" style="margin:0 0 12px">For anything else, fan mail goes straight to the show.</p><a class="btn line" href="{L["fanmail"]}" rel="noopener">Send fan mail</a></div></aside>
</div></section>
<script>{GUEST_JS.replace("__END__", FORM_ENDPOINT).replace("__TO__", GUEST_EMAIL)}</script>''')

# ---------- 404, sitemap, robots, CNAME ----------
page("404.html", f"Page not found | {SHOW}", f"This page isn't on the {SHOW} website. Browse every episode of the podcast instead.",
 '<section class="pagehead"><div class="wrap"><h1>Wrong number.</h1><p class="lead">That page isn\'t here. Try the episode list instead.</p><div class="actions" style="margin-top:24px"><a class="btn" href="/episodes.html">All episodes</a><a class="btn line" href="/">Home</a></div></div></section>')
urls = ["", "episodes.html", "watch.html", "about.html", "listen.html", "guest.html"] + [e["url"] for e in E]
lm = {u: E[0]["iso"] for u in urls[:6]}; lm.update({e["url"]: e["iso"] for e in E})
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOMAIN}/{u}</loc><lastmod>{lm[u]}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
open(os.path.join(OUT,"CNAME"),"w").write("www.illcallmyguypod.com\n")
print("built", len(urls)+1, "pages")
