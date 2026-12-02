# my-videos

Plans and inputs for videos made with this engine. `bounce/clips/` is ignored by git (renders are large), so the
parts needed to rebuild a video live here.

- `huss_pigeon/` : script.txt, plan.json (the staging), timings.json + audio/vo_raw.mp3 (the narration it was timed
  to), and make_plan.py (generates plan.json). To rebuild: copy the folder's files into `bounce/clips/huss_pigeon/`
  (audio/ too), then `python make_video.py check huss_pigeon` and `python make_video.py final huss_pigeon`.
- `demo/` : the demo with the "huss" sound and Mia saying it.

The finished videos are kept outside the repo (renders are large).
