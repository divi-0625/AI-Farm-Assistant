# 🌾 AI Farm Assistant

A voice-powered assistant that helps farmers get crop-specific advice using natural language and audio responses.

## 🎯 Features

- 🎤 Voice input using microphone
- 💬 Text and audio response from AI
- 🚜 Crop-specific recommendations (e.g., fertilizer, irrigation)
- 🖼️ Intuitive frontend with tactile feedback and glowing mic button
- ⚡ Fast and lightweight backend powered by FastAPI

## 🛠️ Tech Stack

- **Frontend**: HTML, CSS, JavaScript
- **Backend**: FastAPI (Python)
- **Model**: Rule-based logic or FLAN-T5 (optional)
- **Speech**: Google Speech Recognition + gTTS

## 🧠 Response System Design

This assistant uses two distinct response mechanisms:

### 1. FLAN-T5 (Primary AI Model)

- **Model**: FLAN-T5 (Fine-tuned Language Net by Google)
- **Purpose**: Handles open-ended, natural language queries from farmers
- **Training**: Fine-tuned on real farmer questions for domain-specific understanding
- **Deployment**: Runs locally via Hugging Face Transformers in `backend/models/`

### 2. Rule-Based System (Fixed Advisory Logic)

- **Purpose**: Provides consistent, predefined responses for fertilizer and irrigation queries
- **Source**: Uses `rules.json` and `rules.py` to match exact questions
- **Design**: Lightweight and fast, ideal for known, unchanging agricultural facts

> These two systems operate independently. The rule-based module is not a fallback — it is a dedicated engine for structured crop advisory.

## 📦 Folder Structure
AI-Farm-Assistant/ 
├── backend/ 
  ├── models/
  ├── main.py   
  ├── assistant.py  
  ├── rules.py  
  ├── rules.json   
  └── requirements.txt 
├── frontend/  
  ├── index.html  
  ├── style.css  
  ├── script.js │  
  └── farm 1.jpg 
├── README.md 
├── .gitignore


## 🚀 How to Run

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

```
## Frontend
Open frontend/index.html directly in your browser(GoogleChrome recommended)

## 🤝 Contributors
- Divya — Design, frontend, backend, model integration
