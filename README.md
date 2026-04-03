# GitHub Pages: normalization comparisons

This generates a static page that displays, per example, the transcript and playable audio clips for:

- AsyncAI TTS with normalization **on** (shown on the demo page)
- ElevenLabs
- Google Cloud TTS (streaming WebSocket sample: `google_tts_websocket.wav`)

Optional files such as `async_websocket_norm_off.wav` are copied for completeness but not shown on the page.

## Expected input folder layout

Default input path is `~/Desktop/normalization_results/` with subfolders like:

- `example 1/`
  - `transcript.txt`
  - `async_websocket_norm_on.wav` (if you accidentally save as `async_websocket_norm_on.wav.wav`, the build script still picks it up)
  - `async_websocket_norm_off.wav` (optional)
  - `elevenlabs_websocket.wav`
  - `google_tts_websocket.wav`

## Build the site (copies audio into docs/)

From this folder:

```bash
python3 scripts/build_normalization_site.py --docs docs
```

By default this **merges** files from `~/Desktop/normalization_results` into `docs/results`: it **does not delete** example folders that only exist under `docs/results`. Use **`--clean-results`** only when you want `docs/results` to become an **exact mirror** of Desktop (that mode removes anything not on Desktop).

To refresh **`manifest.json`** from whatever is already in `docs/results` (no copy):

```bash
python3 scripts/build_normalization_site.py --results docs/results --docs docs
```

Outputs:

- `docs/results/...` (audio + transcripts; merged from Desktop unless `--clean-results`)
- `docs/manifest.json` (built from **`docs/results`**, so it always matches what the site ships)

Then open locally:

```bash
python3 -m http.server -d docs 8000
```

Visit `http://localhost:8000`.

## Publish on GitHub Pages

Option A (simplest): make this folder its own GitHub repo and set Pages to `/docs`.

1. Create a GitHub repo and push the contents of this folder.
2. In GitHub repo settings: **Pages** → **Build and deployment**
   - Source: **Deploy from a branch**
   - Branch: `main`
   - Folder: `/docs`
3. Wait for the Pages deployment, then open the Pages URL.

