File "/opt/render/project/src/app.py", line 3, in <module>
    import streamlit as st
ModuleNotFoundError: No module named 'streamlit'
```[cite: 13]

GitHub'a yüklediğin **`app.py`** dosyasının içinde hâlâ **eski Streamlit kodu** duruyor — yani yeni FastAPI kodu üzerine yapıştırılmamış (ya da eski halini İndirilenler'e kaydetmişsin).

Bilgisayarla hiç uğraşmadan **doğrudan GitHub üzerinden** 15 saniyede düzeltelim:

1. GitHub'da **`gorkemars1/hostsave`** reponu aç ve **`app.py`** dosyasına tıkla.
2. Sağ üstteki **kalem (Edit this file)** simgesine tıkla.
3. İçindeki her şeyi **`Ctrl + A`** ile seçip aşağıdaki **FastAPI** kodunu yapıştır:

```python
import os
import shutil
import tempfile
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel
import yt_dlp

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DownloadRequest(BaseModel):
    url: str
    format: str = "best"


@app.get("/")
def read_root():
    return {"status": "ok", "service": "hostsave-api"}


@app.post("/download")
def download_video(req: DownloadRequest):
    tmp_dir = tempfile.mkdtemp()
    outtmpl = os.path.join(tmp_dir, "%(title).80s.%(ext)s")

    ydl_opts = {
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
    }

    if req.format == "mp3":
        ydl_opts["format"] = "bestaudio/best"
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    elif req.format == "1080":
        ydl_opts["format"] = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best"
    elif req.format == "720":
        ydl_opts["format"] = "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best"
    else:
        ydl_opts["format"] = "best[ext=mp4]/best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(req.url, download=True)

        files = os.listdir(tmp_dir)
        if not files:
            raise HTTPException(status_code=500, detail="Dosya indirilemedi.")

        file_path = os.path.join(tmp_dir, files[0])
        return FileResponse(
            path=file_path,
            filename=files[0],
            media_type="application/octet-stream",
            background=BackgroundTask(shutil.rmtree, tmp_dir, True),
        )
    except Exception as e:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(e))
