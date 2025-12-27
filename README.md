# Real-Time Voice Translation with Lip Sync

A FastAPI-based application that performs automatic speech recognition (ASR), translation, text-to-speech (TTS), and lip-sync on video files. Upload a video, translate the speech to another language, generate new audio, and sync lips accordingly.

## Features

- **ASR (Automatic Speech Recognition)**: Transcribe audio from video using OpenAI Whisper
- **Translation**: Translate text using Helsinki-NLP's MarianMT models
- **TTS (Text-to-Speech)**: Generate speech audio using pyttsx3
- **Lip Sync**: Synchronize lip movements with new audio using Wav2Lip
- **Async Processing**: Background job processing with status tracking
- **REST API**: Simple API for file upload, processing, and result retrieval

## Architecture

```
├── app/
│   ├── api/           # API endpoints
│   │   ├── upload.py  # File upload
│   │   ├── process.py # Job processing
│   │   └── media.py   # Output retrieval
│   ├── core/          # Core utilities
│   │   ├── jobs.py    # Job management
│   │   └── storage.py # File storage
│   ├── services/      # Processing services
│   │   ├── asr.py     # Speech recognition
│   │   ├── translate.py # Translation
│   │   ├── tts.py     # Text-to-speech
│   │   └── lipsync.py # Lip synchronization
│   └── data/          # Working directory
│       ├── uploads/   # Uploaded files
│       ├── jobs/      # Job metadata
│       └── outputs/   # Final videos
├── main.py            # FastAPI application
├── pipeline.py        # Processing pipeline
└── requirements.txt   # Dependencies
```

## Prerequisites

- Python 3.8 or higher
- Windows/Linux/macOS

## Setup Instructions

### 1. Clone or Download the Project

```bash
cd realtimevoicet
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install imageio-ffmpeg (For Video Processing Without System FFmpeg)

```bash
pip install imageio-ffmpeg
```

This package includes bundled ffmpeg binaries and is required for processing video files without installing system ffmpeg.

### 5. Pre-trained Models

The application uses the following pre-trained models:

#### a) **Whisper (ASR)**
- **Model**: `openai-whisper` (small model by default)
- **Auto-downloaded**: Yes, downloads automatically on first use
- **Location**: `~/.cache/whisper/` (Windows: `C:\Users\<username>\.cache\whisper\`)
- **Size**: ~461 MB for "small" model
- **Change model**: Edit `app/services/asr.py`, line `model = whisper.load_model("small")` to use `tiny`, `base`, `small`, `medium`, or `large`

#### b) **MarianMT (Translation)**
- **Model**: `Helsinki-NLP/opus-mt-en-hi` (English to Hindi)
- **Auto-downloaded**: Yes, downloads automatically on first use via Hugging Face Transformers
- **Location**: `~/.cache/huggingface/` (Windows: `C:\Users\<username>\.cache\huggingface\`)
- **Size**: ~300 MB
- **Change language**: Edit `app/services/translate.py`, modify `model_name` variable
  - Available models: https://huggingface.co/Helsinki-NLP
  - Examples: `opus-mt-en-es` (Spanish), `opus-mt-en-fr` (French), `opus-mt-en-de` (German)

#### c) **pyttsx3 (TTS)**
- **Model**: System TTS engine (no download required)
- **Windows**: SAPI5
- **Linux**: espeak
- **macOS**: NSSpeechSynthesizer

#### d) **Wav2Lip (Lip Sync)** ⚠️
- **Model**: `wav2lip.pth` checkpoint file
- **Auto-downloaded**: No, requires manual download
- **Where to place**: Project root directory or specify path in `app/services/lipsync.py`
- **Download from**: https://github.com/Rudrabha/Wav2Lip
- **Size**: ~150 MB
- **Note**: Also requires the Wav2Lip repository cloned in the project directory

**To set up Wav2Lip:**
```bash
# Clone Wav2Lip repository
git clone https://github.com/Rudrabha/Wav2Lip.git wav2lip

# Download pre-trained weights
# Download wav2lip.pth from: https://github.com/Rudrabha/Wav2Lip
# Place it in the project root directory
```

### 6. Directory Structure (Auto-created)

The following directories are created automatically when the app starts:
```
app/data/
├── uploads/   # Uploaded video/audio files
├── jobs/      # Job status JSON files
└── outputs/   # Final processed videos
```

## Running the Application

### Start the Server

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

API Documentation (Swagger UI): `http://localhost:8000/docs`

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Usage Examples

### 1. Upload a Video/Audio File

**Endpoint**: `POST /upload/`

**cURL Example**:
```bash
curl -X POST "http://localhost:8000/upload/" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_video.mp4"
```

**Python Example**:
```python
import requests

url = "http://localhost:8000/upload/"
files = {"file": open("your_video.mp4", "rb")}
response = requests.post(url, files=files)
print(response.json())
# {"upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a", "status": "uploaded"}
```

**Response**:
```json
{
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "status": "uploaded"
}
```

### 2. Start Processing Job

**Endpoint**: `POST /process/`

**cURL Example**:
```bash
curl -X POST "http://localhost:8000/process/" \
  -H "Content-Type: application/json" \
  -d '{
    "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
    "target_language": "hi"
  }'
```

**Python Example**:
```python
import requests

url = "http://localhost:8000/process/"
data = {
    "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
    "target_language": "hi"  # Hindi
}
response = requests.post(url, json=data)
print(response.json())
# {"job_id": "db5ec300-725a-49a4-8355-05805d809a44", "status": "queued"}
```

**Request Body**:
```json
{
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "target_language": "hi"
}
```

**Response**:
```json
{
  "job_id": "db5ec300-725a-49a4-8355-05805d809a44",
  "status": "queued"
}
```

### 3. Check Processing Status

**Endpoint**: `GET /process/{job_id}/status`

**cURL Example**:
```bash
curl -X GET "http://localhost:8000/process/db5ec300-725a-49a4-8355-05805d809a44/status"
```

**Python Example**:
```python
import requests

job_id = "db5ec300-725a-49a4-8355-05805d809a44"
url = f"http://localhost:8000/process/{job_id}/status"
response = requests.get(url)
print(response.json())
```

**Response (Processing)**:
```json
{
  "job_id": "db5ec300-725a-49a4-8355-05805d809a44",
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "stage": "translate",
  "status": "running",
  "error": null
}
```

**Response (Completed)**:
```json
{
  "job_id": "db5ec300-725a-49a4-8355-05805d809a44",
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "stage": "completed",
  "status": "completed",
  "error": null
}
```

**Response (Failed)**:
```json
{
  "job_id": "db5ec300-725a-49a4-8355-05805d809a44",
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "stage": "asr",
  "status": "failed",
  "error": "Failed to transcribe audio: [Error details]"
}
```

**Processing Stages**:
- `queued` → Initial state
- `asr` → Speech recognition
- `translate` → Translation
- `tts` → Text-to-speech
- `lipsync` → Lip synchronization
- `completed` → Finished successfully

### 4. Download Processed Video

**Endpoint**: `GET /media/{job_id}`

**cURL Example**:
```bash
curl -X GET "http://localhost:8000/media/db5ec300-725a-49a4-8355-05805d809a44" \
  --output final_video.mp4
```

**Python Example**:
```python
import requests

job_id = "db5ec300-725a-49a4-8355-05805d809a44"
url = f"http://localhost:8000/media/{job_id}"
response = requests.get(url)

if response.status_code == 200:
    with open("final_video.mp4", "wb") as f:
        f.write(response.content)
    print("Video downloaded successfully!")
else:
    print(response.json())
    # {"error": "Output not ready"}
```

**Browser**: Simply open `http://localhost:8000/media/{job_id}` in your browser

### 5. Check Upload Status

**Endpoint**: `GET /upload/{upload_id}/status`

**cURL Example**:
```bash
curl -X GET "http://localhost:8000/upload/dc24bba7-94e3-4a1e-9593-69985c50ee1a/status"
```

**Response**:
```json
{
  "upload_id": "dc24bba7-94e3-4a1e-9593-69985c50ee1a",
  "status": "uploaded"
}
```
