#!/usr/bin/env python3
"""Search and download free stock photos/videos from Pixabay (Pixabay Content License: free, no credit required).

Needs the environment variable PIXABAY_API_KEY (set in the cloud environment's settings, never in code or chat).
Usage:
  python3 pixabay.py search "perfume bottle" --type video [--n 8] [--orientation vertical]
  python3 pixabay.py get video 123456 OUT.mp4 [--size large|medium|small]
  python3 pixabay.py get photo 123456 OUT.jpg
Search prints id, size, duration, tags and preview URL so the best match can be picked.
"""
import argparse, json, os, sys, urllib.parse, urllib.request

KEY = os.environ.get("PIXABAY_API_KEY")
if not KEY: sys.exit("PIXABAY_API_KEY is not set: add it in the cloud environment settings, then start a new session.")

def api(kind, **params):
    base = "https://pixabay.com/api/videos/" if kind == "video" else "https://pixabay.com/api/"
    q = urllib.parse.urlencode({"key": KEY, "safesearch": "true", **params})
    with urllib.request.urlopen(f"{base}?{q}", timeout=30) as r:
        return json.load(r)

ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--type", choices=["video", "photo"], default="video")
s.add_argument("--n", type=int, default=8); s.add_argument("--orientation", choices=["all", "horizontal", "vertical"], default="all")
g = sub.add_parser("get"); g.add_argument("type", choices=["video", "photo"]); g.add_argument("id"); g.add_argument("out")
g.add_argument("--size", default="large")
a = ap.parse_args()

if a.cmd == "search":
    params = {"q": a.query, "per_page": max(3, min(a.n, 200))}
    if a.type == "photo" and a.orientation != "all": params["orientation"] = a.orientation
    hits = api(a.type, **params)["hits"]
    if a.type == "video" and a.orientation == "vertical":
        hits = [h for h in hits if h["videos"]["large"]["height"] > h["videos"]["large"]["width"]] or hits
    for h in hits[: a.n]:
        if a.type == "video":
            v = h["videos"]["large"] if h["videos"]["large"]["url"] else h["videos"]["medium"]
            print(f'{h["id"]:>9}  {v["width"]}x{v["height"]}  {h["duration"]:>3}s  {h["tags"]}  {h["pageURL"]}')
        else:
            print(f'{h["id"]:>9}  {h["imageWidth"]}x{h["imageHeight"]}  {h["tags"]}  {h["pageURL"]}')
else:
    hit = api(a.type, id=a.id)["hits"][0]
    if a.type == "video":
        vids = hit["videos"]; url = next(vids[k]["url"] for k in [a.size, "large", "medium", "small"] if vids.get(k, {}).get("url"))
    else:
        url = hit.get("largeImageURL") or hit["webformatURL"]
    urllib.request.urlretrieve(url, a.out)
    print(f"saved {a.out}  (Pixabay {a.type} {a.id}: {hit['tags']})")
