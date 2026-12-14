#!/usr/bin/env python3
"""Naya video Video Library website par chadhao — ek command me.

Usage:
  python3 add-video.py --file /path/video.mp4 --title "Title" --category Maths \
      --description-file caption.txt --hashtags "#maths #reels" \
      --pinned "Pinned comment" [--poster-at 10] [--duration "40 sec"]

Kya karta hai:
  1. Video Google Drive par upload (high-quality download ke liye)
  2. Poster frame nikaal kar posters/ me rakhta hai
  3. videos.json me nayi entry sabse upar jodta hai
  4. Git commit + push — GitHub Pages site apne aap update ho jati hai
"""
import argparse, json, os, re, subprocess, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVE_CLI = "/opt/hatch/bin/hatch_gws_cli"

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("FAIL:", " ".join(cmd), "\n", r.stderr[-500:]); sys.exit(1)
    return r.stdout

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--category", required=True, help="Maths / Kahani / Promo / ...")
    ap.add_argument("--description", default="")
    ap.add_argument("--description-file", default="")
    ap.add_argument("--hashtags", default="")
    ap.add_argument("--pinned", default="")
    ap.add_argument("--poster-at", type=float, default=8)
    ap.add_argument("--duration", default="")
    a = ap.parse_args()

    desc = open(a.description_file).read().strip() if a.description_file else a.description
    vid_id = slugify(a.title) + "-" + datetime.date.today().strftime("%Y%m%d")

    # 1. Drive upload
    name = os.path.basename(a.file)
    out = run([DRIVE_CLI, "drive", "files", "create",
               "--json", json.dumps({"name": name, "mimeType": "video/mp4"}),
               "--upload", os.path.abspath(a.file)])
    drive_id = json.loads(out)["id"]
    print("Drive id:", drive_id)

    # 1b. Anyone-with-link viewer — warna site par "request access" aata hai.
    run([DRIVE_CLI, "drive", "permissions", "create",
         "--params", json.dumps({"fileId": drive_id}),
         "--json", json.dumps({"type": "anyone", "role": "reader"})])
    print("Sharing: anyone with link can view/download")

    # duration auto
    dur = a.duration
    if not dur:
        d = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "csv=p=0", a.file]).strip()
        dur = f"{round(float(d))} sec"

    # 2. Poster
    poster_rel = f"posters/{vid_id}.jpg"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.poster_at), "-i", a.file,
         "-frames:v", "1", "-vf", "scale=540:-1", os.path.join(HERE, poster_rel)])

    # 3. videos.json prepend
    path = os.path.join(HERE, "videos.json")
    data = json.load(open(path))
    data["videos"] = [v for v in data["videos"] if v["id"] != vid_id]
    # Permanent video number: next after the highest existing number.
    next_number = max([v.get("number", 0) for v in data["videos"]] + [0]) + 1
    data["videos"].insert(0, {
        "number": next_number,
        "id": vid_id, "title": a.title, "category": a.category,
        "date": datetime.date.today().isoformat(), "duration": dur,
        "poster": poster_rel, "drive_id": drive_id,
        "description": desc, "hashtags": a.hashtags,
        "pinned_comment": a.pinned,
    })
    json.dump(data, open(path, "w"), ensure_ascii=False, indent=1)

    # 4. Push
    run(["git", "-C", HERE, "add", "-A"])
    run(["git", "-C", HERE, "commit", "-m", f"Add video: {a.title}"])
    run(["git", "-C", HERE, "push"])
    print("DONE — site 1-2 minute me update ho jayegi.")

if __name__ == "__main__":
    main()
