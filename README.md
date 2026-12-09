# SignBridge

**Breaking Communication Barriers Through Technology.**

SignBridge is a single-page, AI-powered sign language to English translation web application built with React, Vite, Tailwind CSS, FastAPI, OpenCV, and PyTorch.

---

## Architecture Overview

- **Frontend (`frontend/`)**: Independently deployable React + Vite + Tailwind CSS single-page application (Vercel-ready).
- **Backend (`backend/`)**: Independently deployable Python FastAPI server with OpenCV frame extraction, PyTorch inference, and modular decoding/translation layers.
- **ML Pipeline (`backend/app/ml/`)**:
  - **Default Active Model (`videomae_sign`)**: Uses the publicly available PyTorch VideoMAE sign language model (`ihsanahakiim/videomae-base-finetuned-signlanguage`) via Hugging Face `transformers`.
  - **Custom Kaggle Checkpoint Integration (`how2sign_continuous`)**: Preserves a clean `SignLanguageModel` adapter in `backend/app/ml/adapters/how2sign.py` for integrating `best_how2sign_continuous_model.pt` from your Kaggle notebook (`asl-modular-2026-slr-cslr-slt`).

---

## Local Setup Instructions

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

> On first startup with `MODEL_ARCHITECTURE=videomae_sign`, the backend downloads `ihsanahakiim/videomae-base-finetuned-signlanguage` from Hugging Face and caches it locally.

### 2. Frontend Setup

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Switching to Your Custom Kaggle Checkpoint (`best_how2sign_continuous_model.pt`)

1. Place `best_how2sign_continuous_model.pt` inside `backend/models/`.
2. Add your `nn.Module` architecture and decoding logic from `asl-modular-2026-slr-cslr-slt` into `backend/app/ml/adapters/how2sign.py`.
3. Update `backend/.env`:
   ```env
   MODEL_ARCHITECTURE=how2sign_continuous
   CHECKPOINT_PATH=models/best_how2sign_continuous_model.pt
   ```
4. Restart the FastAPI backend.

---

## API Documentation

Interactive Swagger docs are available at `http://localhost:8000/docs` when the backend is running.

### `GET /api/health`
Returns server status and actual model initialization state:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "architecture": "videomae_sign (ihsanahakiim/videomae-base-finetuned-signlanguage)",
  "device": "cpu"
}
```

### `POST /api/translate`
Accepts `multipart/form-data` with field `video` (`.mp4`, `.mov`, `.avi`, `.webm`).

Example response:
```json
{
  "success": true,
  "translation": "Hello.",
  "glosses": ["HELLO"],
  "confidence": 0.8742,
  "processing_time": 1.42,
  "model": "videomae_sign (ihsanahakiim/videomae-base-finetuned-signlanguage)"
}
```
