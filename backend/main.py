from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import whisper
import os
import tempfile
from shutil import which

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"])

class Item(BaseModel):
    url: str

modelo = None

def get_model():
    global modelo
    if modelo is None:
        # troque "tiny" por "base"/"small"/"medium" se quiser mais precisão (mais RAM/tempo)
        modelo = whisper.load_model("tiny")
    return modelo

@app.on_event("startup")
def load_model_on_startup():
    # tenta carregar o modelo ao iniciar, opcional (reduz latência na primeira requisição)
    try:
        get_model()
    except Exception:
        # falhar aqui não impede o app de subir; o modelo será carregado na 1ª transcrição
        pass

def check_ffmpeg():
    return which("ffmpeg") is not None

@app.post("/transcrever")
async def transcrever(item: Item):
    try:
        if not check_ffmpeg():
            raise HTTPException(status_code=500, detail="ffmpeg não encontrado no PATH do servidor")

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
                raise Exception("Áudio não foi baixado corretamente")

            model = get_model()
            resultado = model.transcribe(arquivo_audio, language='pt')
            texto = resultado.get('text', '')

        return {"texto": texto}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
