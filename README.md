# Video Library

Anish ke saare video ek jagah — download (high quality) + Instagram caption copy, mobile friendly.
Site GitHub Pages par hai; video files Google Drive par; list `videos.json` se banti hai.

## Naya video kaise jodein (Muse ke liye)

Ek command:

```bash
cd ~/workspace/video-library
python3 add-video.py --file /path/video.mp4 --title "Video ka title" \
  --category Maths --description-file caption.txt \
  --hashtags "#maths #reels" --pinned "Pinned comment" --poster-at 8
```

Script khud: Drive upload → poster frame → videos.json entry → git push.
Site 1-2 minute me apne aap update ho jati hai.

## Files
- `index.html` — site (mobile-first, search + category filter, copy buttons, Drive preview)
- `videos.json` — video list (naya video sabse upar)
- `posters/` — thumbnail images
- `add-video.py` — naya video chadhane ki script
