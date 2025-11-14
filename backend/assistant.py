import os
import platform
import json
import speech_recognition as sr
from googletrans import Translator
from gtts import gTTS
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# -------------------------------
# Configuration
# -------------------------------
MODEL_PATH = "models/flan-t5-finetuned-v3"
LANG_CODE_MAP = {
    "en-US": "en",
    "hi-IN": "hi",
    "ta-IN": "ta"
}

# -------------------------------
# Load model
# -------------------------------
print("🔁 Loading local Flan-T5 model...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)

device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
print(f"✅ Model loaded successfully on {device}.")

# -------------------------------
# Load rule-based data
# -------------------------------
with open("rules.json", "r", encoding="utf-8") as f:
    RULES = json.load(f)
print("⚙️ Rule-based knowledge loaded successfully.")

# -------------------------------
# Utilities
# -------------------------------
recognizer = sr.Recognizer()
translator = Translator()

def speak(text, lang_code):
    """Convert text to speech."""
    tts = gTTS(text=text, lang=lang_code)
    filename = "reply.mp3"
    tts.save(filename)

# -------------------------------
# Rule-based response system
# -------------------------------
def get_rule_based_response(user_text):
    user_text_lower = user_text.lower()
    for rule_name, rule_data in RULES.items():
        for keyword in rule_data["keywords"]:
            if keyword.lower() in user_text_lower:
                return rule_data["response"]
    return None

# -------------------------------
# AI-based generation
# -------------------------------
def get_farm_response(question):
    prompt = (
        "You are an agricultural expert helping farmers solve crop problems.\n"
        "Q: Why do rice plants have brown spots?\n"
        "A: Brown spots may be caused by fungal infection or nutrient deficiency. Use fungicide and check soil nutrients.\n\n"
        f"Q: {question.strip()}?\n"
        "A:"
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    outputs = model.generate(
        **inputs,
        max_length=200,
        do_sample=True,
        top_p=0.95,
        temperature=0.8,
        no_repeat_ngram_size=3
    )
    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# -------------------------------
# Voice Processing
# -------------------------------
def process_audio(audio_data, target_language="en-US"):
    try:
        gt_lang = LANG_CODE_MAP.get(target_language, "en")

        # 🎤 Convert speech → text
        text = recognizer.recognize_google(audio_data, language=target_language)
        print(f"📝 User said: {text}")

        # ⚙️ Step 1: Check rule-based response
        rule_response = get_rule_based_response(text)
        if rule_response:
            print("⚙️ Rule-based response selected.")
            speak(rule_response, gt_lang)
            return {"query_text": text, "response_text": rule_response, "source": "rule-based"}

        # 🧠 Step 2: Use AI model if no rule match
        print("🧠 Using AI model for response...")
        text_en = translator.translate(text, dest="en").text
        response_en = get_farm_response(text_en)

        # Translate back if not English
        response_native = translator.translate(response_en, dest=gt_lang).text if gt_lang != "en" else response_en

        speak(response_native, gt_lang)
        return {"query_text": text, "response_text": response_native, "source": "ai-model"}

    except Exception as e:
        return {"error": str(e)}

# -------------------------------
# Capture microphone
# -------------------------------
def capture_audio(timeout=None, phrase_time_limit=None, language="en-US"):
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("🎤 Listening... speak now. Click Enter to stop.")
        audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        return audio

# -------------------------------
# Main run
# -------------------------------
if __name__ == "__main__":
    print("🌾 AI FARM ASSISTANT — Hybrid (Rules + AI)")
    print("Languages: en-US (English), hi-IN (Hindi), ta-IN (Tamil)")
    lang = input("Select language (en-US / hi-IN / ta-IN): ").strip() or "en-US"

    audio = capture_audio(language=lang)
    result = process_audio(audio, target_language=lang)

    if "error" in result:
        print("❌ Error:", result["error"])
    else:
        print(f"🧩 Source: {result['source']}")
        print(f"Query: {result['query_text']}")
        print(f"Response: {result['response_text']}")
