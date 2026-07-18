from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import whisper
import os
import tempfile

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"])

class Item(BaseModel):
    url: str

modelo = None

def get_model():
    global modelo
    if modelo is None:
        modelo = whisper.load_model("tiny")
    return modelo

@app.post("/transcrever")
async def transcrever(item: Item):
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
                'outtmpl': os.path.join(tmpdir, 'audio.%(ext)s'),
                'quiet': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([item.url])

            arquivo_audio = os.path.join(tmpdir, 'audio.mp3')
            if not os.path.exists(arquivo_audio):
                raise Exception("Áudio não foi baixado")

            model = get_model()
            resultado = model.transcribe(arquivo_audio, language='pt')
            return {"texto": resultado['text']}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))