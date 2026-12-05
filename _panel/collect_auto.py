"""Otomatik toplayıcı (GitHub Actions, saatlik). Şu an: YouTube Data API v3 (env YT_API_KEY).
Anahtar yoksa hiçbir şey yazmaz. Çıktı: panel/auto.json içinde bugünün şifreli kaydı.
"""
import datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from panel_crypto import store

CHANNEL = "UC6B4dLyKrtlWxrBkEtzLPxA"  # @Bhrkcgame
GAME_WORDS = [("melonwars", r"melon\s*wars|karpuz"), ("flight217", r"flight\s*217"), ("wingsuit", r"wingsuit"),
              ("ironsails", r"iron\s*sails|barbaros"), ("eggbalance", r"egg\s*balance|yumurta")]


def game_of(title):
    for g, rx in GAME_WORDS:
        if re.search(rx, title, re.I): return g
    return "studio"


def yt(path, **q):
    q["key"] = os.environ["YT_API_KEY"]
    url = "https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q)
    return json.load(urllib.request.urlopen(url, timeout=30))


def youtube():
    ch = yt("channels", part="statistics,contentDetails", id=CHANNEL)["items"][0]
    s = ch["statistics"]; uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        try:
            r = yt("playlistItems", part="contentDetails", playlistId=uploads, maxResults=50, **({"pageToken": page} if page else {}))
        except urllib.error.HTTPError as e:
            if e.code == 404: break  # no public uploads yet
            raise
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        page = r.get("nextPageToken")
        if not page: break
    videos = []
    for i in range(0, len(ids), 50):
        for v in yt("videos", part="snippet,statistics", id=",".join(ids[i:i + 50])).get("items", []):
            st = v["statistics"]; title = v["snippet"]["title"]
            videos.append({"platform": "youtube", "game": game_of(title), "title": title, "url": "https://youtu.be/" + v["id"],
                           "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)) if "likeCount" in st else None,
                           "comments": int(st.get("commentCount", 0)) if "commentCount" in st else None})
    social = {"followers": int(s.get("subscriberCount", 0)), "views": int(s.get("viewCount", 0)), "posts": int(s.get("videoCount", 0)),
              "handle": "@Bhrkcgame", "url": "https://www.youtube.com/@Bhrkcgame"}
    return social, videos


if __name__ == "__main__":
    if not os.environ.get("YT_API_KEY"):
        print("YT_API_KEY yok: atlandı"); sys.exit(0)
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3)))
    social, videos = youtube()
    snap = {"t": now.isoformat(timespec="minutes"), "social": {"youtube": social}, "videos": videos, "stores": [], "src": ["YouTube Data API"]}
    print("yazıldı:", store("auto", now.strftime("%Y-%m-%d"), snap), social["followers"], len(videos))
