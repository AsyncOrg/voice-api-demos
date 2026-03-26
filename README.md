# GitHub Pages: normalization comparisons

This generates a static page that displays, per example, the transcript and playable audio clips for:

- AsyncAI TTS with normalization **on**
- AsyncAI TTS with normalization **off**
- ElevenLabs

## Expected input folder layout

Default input path is `~/Desktop/normalization_results/` with subfolders like:

- `example 1/`
  - `transcript.txt`
  - `async_websocket_norm_on.wav`
  - `async_websocket_norm_off.wav`
  - `elevenlabs_websocket.wav`

## Build the site (copies audio into docs/)

From this folder:

```bash
python3 scripts/build_normalization_site.py --docs docs
```

Outputs:

- `docs/results/...` (copied audio + transcripts)
- `docs/manifest.json` (used by the page)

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

