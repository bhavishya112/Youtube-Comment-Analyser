---
title: V.I.S.I.O.N. YouTube Comment Analyzer
emoji: 🐦‍🔥
colorFrom: red
colorTo: pink
sdk: docker
app_port: 7860
short_description: Host the full V.I.S.I.O.N. comment analysis app
---

# VISION - Youtube Comment Analysis
developer - BHAVISHYA SHARMA

[Video Demo](vision.mp4) <br>
[Architecture](architecture.drawio.svg)<br>
[Development Scratchpad](idea.md)<br>

## Overview
This Project focuses on clustering youtube comments and getting useful insights from them in the form of a dashboard.<br>
I didn't want to spend my useful 10-20 minutes (per video) reading comments on youtube video just to satisfy my curiosity about knowing people's reaction on that video.<br>
Later It got converted to a system for youtube creators.<br>

## Hugging Face hosting

The Space runs the Streamlit app and imports analysis functions from `backend/`
directly in one process. The `.github/workflows/sync-space.yml` workflow syncs
the repository to Hugging Face whenever `main` is updated. Configure these
GitHub repository settings once:

- Actions variable `HF_SPACE_REPO` with the target ID, such as `account/space-name`.
- Actions secret `HF_TOKEN` with a Hugging Face token that can write to that Space.

Add these values as Hugging Face Space secrets:

- `YOUTUBE_API_KEY`: a Google YouTube Data API v3 key, for reading comments and video metadata.
- `NIM_API_KEY`: an NVIDIA API key, for comment embeddings and topic summaries.
- `GROQ_API_KEY`: a Groq API key, for BERTopic topic labels (`qwen/qwen3.8-27b`).

`NIM_BASE_URL` is optional and defaults to NVIDIA's OpenAI-compatible API URL.
Set it as a Space variable only when using a different NIM-compatible endpoint.
Hugging Face Spaces provide temporary disk by default; enable persistent storage
if cached comments and downloaded model files should survive restarts.

### Deploy on Render

The root Dockerfile also supports Render Web Services. Create a **New → Web
Service**, connect this repository and branch, choose **Docker**, and keep the
Dockerfile path as `./Dockerfile`. Add `YOUTUBE_API_KEY`, `NIM_API_KEY`, and
`GROQ_API_KEY` as environment variables in the Render service settings. Render
sets `PORT` for the public Streamlit server; the Dockerfile defaults to 7860
for Hugging Face Spaces and local Docker runs. Leave Render's default TCP health
check enabled.

Render's filesystem is ephemeral unless a paid persistent disk is attached.
The app can re-download video data, but cached files and `backend/variables_state.pkl`
will not survive restarts. The pickle file is also shared between sessions, so
multiple concurrent users may overwrite one another's dashboard state.

### Deploy manually

1. Push this repository to GitHub, including the Dockerfile and `space-requirements.txt`.
2. On Hugging Face, create a new Space and select **Docker** as the SDK.
3. Add the three API keys above under **Settings → Variables and secrets → Secrets**.
   Add `NIM_BASE_URL` under Variables only if you need to override the default.
4. Push the repository contents to the Space's Git repository, or configure the
   GitHub workflow described above and push to `main`.
5. Watch the Space **Logs** until the Docker build completes and the Space is
   running, then open the Space URL and submit a public YouTube video URL.

For GitHub Actions deployment, set the repository variable `HF_SPACE_REPO` to
`username/space-name` and the repository secret `HF_TOKEN` to a Hugging Face
write token with access to that Space. The workflow deploys on pushes to `main`
and can also be started from the Actions tab with **workflow_dispatch**.

## Specs
API used for downloading comments : Youtube Data API v3<br>
Clustering Comments : Bertopic + Local LLM (topic 
generation)<br>
Embedding : AkshitaS/bhasha-embed-v0<br>
Frontend  : Streamlit<br>
Orchestration : Python functions imported directly by Streamlit<br>
Topic Generation and Categorization : NVIDIA NIM (nvidia/nemotron-3.5-bolt-e4b)<br>

## Local Setup
1. Get anaconda environment ready using environment.yml
2. Set `NIM_API_KEY` and, optionally, `NIM_BASE_URL` in the root `.env` file.

## Usage
1. Start the Streamlit app using `streamlit run streamlit_app.py --server.runOnSave false`.
2. Enter a YouTube URL; Streamlit runs the analysis functions from `backend/` directly.
3. For Streamlit Community Cloud, set the app's main file to `streamlit_app.py`.

## Logs
If any Error happens, you'll hear a 1 sec Beep Sound, just open both terminals to see what's wrong in case something goes wrong.


   





