"""
Auto Caption Generator — Streamlit App
Upload video/audio -> Whisper (faster-whisper) -> Auto Captions + SRT / VTT / TXT

Free, no API key needed. Works on Streamlit Cloud.
GitHub: push this folder, then deploy on share.streamlit.io
"""

import os
import tempfile
import subprocess
from datetime import timedelta

import streamlit as st


# ---------------- Page config ----------------
st.set_page_config(
    page_title="Auto Caption Generator",
    page_icon="🎬",
    layout="wide",
)

st.markdown("""
<style>
    .main-title { font-size: 2.4rem; font-weight: 800; margin-bottom: 0; }
    .sub-title { color: #666; font-size: 1.05rem; margin-top: 4px; }
    .stDownloadButton button { width: 100%; }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">🎬 Auto Caption Generator</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Video / Audio upload karo — AI khud captions bana dega. SRT, VTT aur TXT download karo. Free, no API key.</p>', unsafe_allow_html=True)
st.divider()


# ---------------- Helpers ----------------
def format_timestamp(seconds: float) -> str:
    """seconds -> SRT format 00:00:05,000"""
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_timestamp_vtt(seconds: float) -> str:
    """seconds -> VTT format 00:00:05.000"""
    return format_timestamp(seconds).replace(",", ".")


def segments_to_srt(segments) -> str:
    lines = []
    for i, seg in enumerate(segments, start=1):
        lines.append(str(i))
        lines.append(f"{format_timestamp(seg['start'])} --> {format_timestamp(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    return "\n".join(lines)


def segments_to_vtt(segments) -> str:
    lines = ["WEBVTT", ""]
    for seg in segments:
        lines.append(f"{format_timestamp_vtt(seg['start'])} --> {format_timestamp_vtt(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    return "\n".join(lines)


def segments_to_txt(segments) -> str:
    return "\n".join(seg["text"].strip() for seg in segments)


@st.cache_resource(show_spinner=False)
def load_model(model_size: str):
    """Load faster-whisper model once, cache it."""
    from faster_whisper import WhisperModel
    # cpu + int8 = Streamlit Cloud free tier pe chal jata hai
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def extract_audio_if_needed(video_path: str) -> str:
    """Agar file video hai to ffmpeg se wav nikalo, warna wahi file return karo."""
    ext = os.path.splitext(video_path)[1].lower()
    if ext in [".mp3", ".wav", ".m4a", ".ogg", ".flac"]:
        return video_path
    # video -> 16kHz mono wav (Whisper ke liye best)
    wav_path = video_path + ".wav"
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", video_path, "-ar", "16000", "-ac", "1", wav_path],
            check=True, capture_output=True, timeout=600,
        )
        return wav_path
    except Exception:
        # ffmpeg na chale to original file hi Whisper ko de do
        return video_path


# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚙️ Settings")
    model_size = st.selectbox(
        "Model (accuracy vs speed)",
        ["tiny", "base", "small"],
        index=0,
        help="tiny = sab se fast, free tier ke liye best. base = thora behtar. small = best quality, slow.",
    )
    language = st.selectbox(
        "Language",
        ["Auto Detect", "English", "Urdu", "Hindi", "Arabic", "Spanish", "French"],
        index=0,
    )
    lang_map = {
        "Auto Detect": None,
        "English": "en",
        "Urdu": "ur",
        "Hindi": "hi",
        "Arabic": "ar",
        "Spanish": "es",
        "French": "fr",
    }
    st.divider()
    st.markdown("""
    **Kaise chalega?**
    1. GitHub pe ye code push karo
    2. [share.streamlit.io](https://share.streamlit.io) pe deploy karo
    3. Video upload karo, captions ban jayenge

    **Free limits:** Streamlit Cloud free pe 1GB RAM hai, is liye `tiny` model use karo aur lambi video (10 min se zyada) ek baar me na dalo.
    """)


# ---------------- Main UI ----------------
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Video / Audio Upload Karo")
    uploaded = st.file_uploader(
        "MP4, MOV, MKV, MP3, WAV, M4A",
        type=["mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a", "ogg"],
        help="Free tier pe 200MB tak ki file best hai.",
    )
    if uploaded is not None:
        st.video(uploaded)
        st.caption(f"📁 {uploaded.name} — {uploaded.size / (1024*1024):.1f} MB")

with col2:
    st.subheader("2. Captions Generate Karo")
    st.write("Upload ke baad neeche wala button dabao. Pehli baar model download hoga (1-2 min lag sakte hain).")

    generate = st.button("✨ Auto Captions Generate Karo", type="primary", use_container_width=True, disabled=(uploaded is None))

    if uploaded is None:
        st.info("👈 Pehle video ya audio upload karo.")
    elif generate:
        with st.spinner("Model load ho raha hai... pehli baar thora time lagega"):
            model = load_model(model_size)

        # temp file save karo
        suffix = os.path.splitext(uploaded.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getvalue())
            tmp_path = tmp.name

        try:
            with st.spinner("Audio nikal raha hoon..."):
                audio_path = extract_audio_if_needed(tmp_path)

            with st.spinner("🎙️ Sun raha hoon aur captions likh raha hoon..."):
                segments_iter, info = model.transcribe(
                    audio_path,
                    language=lang_map[language],
                    beam_size=5,
                    vad_filter=True,
                )
                segments = [
                    {"start": s.start, "end": s.end, "text": s.text}
                    for s in segments_iter
                ]

            if not segments:
                st.error("Kuch samajh nahi aaya — audio saaf nahi hai ya khamoshi hai. Dusri file try karo.")
            else:
                st.session_state["segments"] = segments
                st.session_state["detected_lang"] = info.language
                st.success(f"✅ Ho gaya! {len(segments)} captions bane. Detected language: {info.language}")

        finally:
            # temp files saaf karo
            for p in [tmp_path, tmp_path + ".wav"]:
                try:
                    if os.path.exists(p):
                        os.remove(p)
                except Exception:
                    pass


# ---------------- Results ----------------
if "segments" in st.session_state and st.session_state["segments"]:
    st.divider()
    st.subheader("3. Captions — Check Karo aur Download Karo")

    segments = st.session_state["segments"]

    # Editable captions
    st.write("Neeche captions edit bhi kar sakte ho — galti ho to theek kar lo:")
    edited_texts = []
    for i, seg in enumerate(segments):
        c1, c2 = st.columns([1, 4])
        with c1:
            st.code(f"{format_timestamp(seg['start'])}", language=None)
        with c2:
            txt = st.text_input(
                f"Caption {i+1}",
                value=seg["text"].strip(),
                key=f"cap_{i}",
                label_visibility="collapsed",
            )
            edited_texts.append(txt)

    # Edited segments wapas banao
    final_segments = [
        {"start": s["start"], "end": s["end"], "text": t}
        for s, t in zip(segments, edited_texts)
    ]

    srt_text = segments_to_srt(final_segments)
    vtt_text = segments_to_vtt(final_segments)
    txt_text = segments_to_txt(final_segments)

    st.divider()
    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button("⬇️ Download SRT", srt_text, file_name="captions.srt", mime="text/plain", use_container_width=True)
        st.caption("CapCut / Premiere / YouTube ke liye")
    with d2:
        st.download_button("⬇️ Download VTT", vtt_text, file_name="captions.vtt", mime="text/vtt", use_container_width=True)
        st.caption("Web player / HTML video ke liye")
    with d3:
        st.download_button("⬇️ Download TXT", txt_text, file_name="captions.txt", mime="text/plain", use_container_width=True)
        st.caption("Sirf text chahiye ho to")

    with st.expander("👀 SRT Preview Dekho"):
        st.code(srt_text[:4000], language=None)

st.divider()
st.caption("Made with faster-whisper (OpenAI Whisper) • Free • No API key • GitHub + Streamlit Cloud ready")
