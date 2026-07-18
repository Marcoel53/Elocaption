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

# Carrega o modelo uma única vez (na primeira requisição)
modelo = None

def get_model():
    global modelo
    if modelo is None:
        # Usa o modelo "base" (bom equilíbrio entre velocidade e qualidade)
        # Opções: "tiny", "base", "small", "medium", "large"
        modelo = whisper.load_model("base")
    return modelo

@app.post("/transcrever")
async def transcrever(item: Item):
    try:
        # 1. Baixa o áudio do vídeo
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
                'outtmpl': os.path.join(tmpdir, 'audio.%(ext)s'),
                'quiet': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([item.url])

            # 2. Localiza o arquivo MP3 gerado
            arquivo_audio = os.path.join(tmpdir, 'audio.mp3')
            if not os.path.exists(arquivo_audio):
                raise Exception("Áudio não foi baixado corretamente")

            # 3. Transcreve com Whisper local
            model = get_model()
            resultado = model.transcribe(arquivo_audio, language='pt')  # ou 'auto' para detectar
            texto = resultado['text']

        return {"texto": texto}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
