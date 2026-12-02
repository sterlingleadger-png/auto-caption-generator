# 🎬 Auto Caption Generator

Video / Audio upload karo — AI khud auto captions bana dega.
**Free, no API key. GitHub + Streamlit Cloud ready.**

## Features
- Video / Audio upload (MP4, MOV, MKV, MP3, WAV, M4A)
- Auto language detect — English, Urdu, Hindi, Arabic, etc.
- Timestamps ke saath captions
- Captions edit kar sakte ho
- Download: **SRT** (CapCut / Premiere / YouTube), **VTT** (web player), **TXT** (sirf text)
- Model: `tiny` (fast, free tier ke liye best) / `base` / `small`

## GitHub + Streamlit pe chalane ke steps (5 minute)

### 1. GitHub pe repo banao
1. GitHub.com pe jao → **New repository** → naam do: `auto-caption-generator`
2. Public rakho → Create karo

### 2. Ye files upload karo
Is folder ki saari files GitHub repo me upload karo:
- `app.py` (main app)
- `requirements.txt`
- `packages.txt` (ffmpeg ke liye — zaroori hai)
- `.streamlit/config.toml` (optional)

GitHub website se seedha **Add file → Upload files** se bhi kar sakte ho, terminal ki zaroorat nahi.

### 3. Streamlit Cloud pe deploy karo
1. [share.streamlit.io](https://share.streamlit.io) pe jao → **Sign in with GitHub**
2. **Create app** dabao
3. Repository: `auto-caption-generator` select karo
4. Branch: `main`, Main file path: `app.py`
5. **Deploy** dabao — 2-3 minute me live link mil jayega

Link kuch aisa hoga:
`https://auto-caption-generator.streamlit.app`

### 4. Use karo
1. Link kholo → Video upload karo
2. Language select karo (ya Auto Detect)
3. **Auto Captions Generate Karo** dabao
4. Captions check / edit karo → SRT download karo

## Apne PC pe chalana ho to
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Free limits (honest baat)
- Streamlit Cloud free pe 1GB RAM hai — is liye `tiny` model rakho
- 10 minute se lambi video ek baar me na dalo, warna slow / fail ho sakta hai
- Pehli baar model download hoga (1-2 min lagte hain), phir fast ho jata hai

## Tech
- Streamlit + faster-whisper (OpenAI Whisper, `int8` CPU mode)
- ffmpeg for audio extraction
