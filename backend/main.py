from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import io
import base64
import speech_recognition as sr
from pydub import AudioSegment
from gtts import gTTS
from assistant import process_audio

app = FastAPI(title="🌾 AI Farm Assistant Backend")

# ✅ Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend URL later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

recognizer = sr.Recognizer()

@app.get("/")
async def root():
    return {"message": "AI Farm Assistant Backend is running!"}


@app.post("/voice-query")
async def voice_query(file: UploadFile = File(...), language: str = Form("en-US")):
    try:
        # 🎧 Read and convert input audio to WAV
        audio_bytes = await file.read()
        audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
        wav_buffer = io.BytesIO()
        audio.export(wav_buffer, format="wav")
        wav_buffer.seek(0)

        with sr.AudioFile(wav_buffer) as source:
            audio_data = recognizer.record(source)

        # 🧠 Get AI response
        result = process_audio(audio_data, target_language=language)
        if "error" in result:
            return JSONResponse(content={"status": "error", "message": result["error"]}, status_code=500)

        # 🔊 Generate speech reply
        tts = gTTS(text=result["response_text"], lang="en")
        audio_output = io.BytesIO()
        tts.write_to_fp(audio_output)
        audio_output.seek(0)

        # 🔁 Convert audio to Base64 (for frontend playback)
        audio_base64 = base64.b64encode(audio_output.read()).decode("utf-8")

        return JSONResponse(content={
            "status": "success",
            "text": result["response_text"],
            "source": result["source"],
            "audio_base64": audio_base64
        })

    except Exception as e:
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
