import os
from pathlib import Path
import streamlit as st
import yt_dlp

# Sayfa ayarları
st.set_page_config(
    page_title="host gorkemars",
    page_icon="🎬",
    layout="centered",
)

st.title("host gorkemars")
st.caption("YouTube, X (Twitter), Instagram ve desteklenen diğer herkese açık videolar için yerel arayüz.")

# Varsayılan kayıt klasörü (Windows İndirilenler klasörü)
default_dir = str(Path.home() / "Downloads")

url = st.text_input("Video Linki", placeholder="https://www.youtube.com/watch?v=...")

col1, col2 = st.columns(2)
with col1:
    format_choice = st.selectbox(
        "Format / Kalite",
        [
            "MP4 - En İyi Kalite",
            "MP4 - 1080p",
            "MP4 - 720p",
            "MP3 - Sadece Ses (192 kbps)",
        ],
    )
with col2:
    output_dir = st.text_input("Kayıt Klasörü", value=default_dir)

# İlerleme çubuğu için yardımcı fonksiyon
progress_bar = st.empty()
status_text = st.empty()

def progress_hook(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        downloaded = d.get("downloaded_bytes", 0)
        if total:
            percent = min(max(downloaded / total, 0.0), 1.0)
            progress_bar.progress(percent)
            speed = d.get("speed")
            speed_str = f"{speed / (1024 * 1024):.2f} MB/sn" if speed else "..."
            status_text.text(f"İndiriliyor... %{percent * 100:.1f} ({speed_str})")
    elif d["status"] == "finished":
        progress_bar.progress(1.0)
        status_text.text("İndirme bitti, dosya işleniyor (ffmpeg)...")

def build_ydl_opts(save_path: str, selected_format: str) -> dict:
    base_opts = {
        "outtmpl": os.path.join(save_path, "%(title).120s.%(ext)s"),
        "progress_hooks": [progress_hook],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }

    if selected_format == "MP3 - Sadece Ses (192 kbps)":
        base_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    elif selected_format == "MP4 - 1080p":
        base_opts.update({
            "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]/best",
            "merge_output_format": "mp4",
        })
    elif selected_format == "MP4 - 720p":
        base_opts.update({
            "format": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]/best",
            "merge_output_format": "mp4",
        })
    else:  # En iyi kalite
        base_opts.update({
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
        })

    return base_opts

# Bilgi ve İndirme butonları
if st.button("İndir", type="primary", use_container_width=True):
    if not url.strip():
        st.warning("Önce bir video linki yapıştır.")
    elif not os.path.isdir(output_dir):
        st.error("Belirttiğin kayıt klasörü bulunamadı.")
    else:
        try:
            progress_bar.progress(0.0)
            status_text.text("Video bilgileri alınıyor...")
            opts = build_ydl_opts(output_dir, format_choice)

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url.strip(), download=True)
                title = info.get("title", "Video")

            status_text.empty()
            st.success(f"Tamamlandı: **{title}**\n\nKlasör: `{output_dir}`")
        except Exception as e:
            status_text.empty()
            progress_bar.empty()
            st.error(f"İndirme sırasında hata oluştu:\n{e}")

st.divider()
st.caption("İpucu: Bir platform hata verirse terminalde `py -m pip install -U yt-dlp` çalıştırarak motoru güncel tutabilirsin.")
