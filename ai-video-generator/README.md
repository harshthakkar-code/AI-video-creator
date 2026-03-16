# AI Video Generator (PoC)

A complete Proof of Concept application that generates a 30–60 second video from a simple text prompt. It uses **Mistral AI** for scriptwriting, **Pexels** for stock footage, **gTTS** for voiceover, and **MoviePy** for professional video editing.

## 🚀 Features

- **Automated Scripting**: Generates a 5-scene JSON script using Mistral AI.
- **Narrative Voiceover**: Converts each scene's text into high-quality speech.
- **Dynamic Footage**: Searches and downloads matching HD stock videos from Pexels.
- **Professional Editing**: Automatically trims clips, loops footage to match audio duration, overlays subtitles, and merges everything into a final 1080p/720p video.
- **Premium UI**: Modern, glassmorphic frontend with real-time status updates.

---

## 🛠️ Prerequisites

1. **Python 3.9+**
2. **FFmpeg**: Essential for MoviePy.
   - **Windows**: [Download FFmpeg](https://ffmpeg.org/download.html), extract, and add the `bin` folder to your System PATH.
3. **ImageMagick**: Required for `TextClip` (subtitles).
   - **Windows**: [Download ImageMagick](https://imagemagick.org/script/download.php#windows). During installation, ensure you check **"Install legacy utilities (e.g. convert)"**.
   - **Note**: MoviePy might need to know the path to ImageMagick. If you encounter errors, set the `change_settings` in your script or ensure the binary is in your PATH.

---

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd ai-video-generator
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Setup**:
   - Rename `.env.example` to `.env`.
   - Add your API Keys:
     - `MISTRAL_API_KEY`: Get it from [Mistral Console](https://console.mistral.ai/).
     - `PEXELS_API_KEY`: Get it from [Pexels API](https://www.pexels.com/api/).

---

## 🏃 How to Run

1. **Start the Backend**:
   ```bash
   uvicorn backend.main:app --reload
   ```
   The backend will be running at `http://127.0.0.1:8000`.

2. **Access the Application**:
   Open Your browser at `http://127.0.0.1:8000`.

---

## 📂 Project Structure

- `backend/`: Core logic, FastAPI endpoints, and AI pipeline services.
- `frontend/`: HTML, CSS, and Vanilla JS UI.
- `temp/`: Temporary storage for scene audio and raw clips (cleaned on each run).
- `output/videos/`: Final rendered MP4 files.

---

## ⚠️ Important Notes

- **Initial Run**: The first time you generate a video, it may take 1-2 minutes depending on internet speed (for downloading stock footage) and CPU power (for rendering).
- **Subtitles**: If subtitles don't appear, double-check your ImageMagick installation.
- **Pexels Quota**: The free tier of Pexels API is limited; ensure your API key is active.

Enjoy creating AI content! 🎬
