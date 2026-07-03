# AURA - Local Offline Desktop Voice Assistant

AURA is a lightweight, fully offline, privacy-first desktop voice assistant designed for laptops and PCs. Unlike always-on assistants, AURA features a clean graphical user interface (GUI) with a single toggle button to control when it is listening.

---

## Architecture & How It Works
1. **Interactive UI (`ui.py`)**: Built with a sleek dark-themed `tkinter` dashboard displaying a real-time status pill and an execution terminal log.
2. **Audio Streaming & VAD (`listener.py`)**: Captures mono-channel audio at 16000Hz via `sounddevice`. Employs a custom RMS-based Voice Activity Detection (VAD) algorithm to buffer frames only when speech is active, ignoring ambient room clicks and keyboard taps.
3. **Offline Speech-To-Text (`stt.py`)**: Integrates `faster-whisper` (utilizing CTranslate2) to perform super-fast transcription on CPU/GPU without sending data online.
4. **Fuzzy Parser (`commands.py`)**: Uses `rapidfuzz` to evaluate command phrases, accommodating fuzzy or mispronounced transcriptions.
5. **Offline Text-To-Speech (`tts.py`)**: Generates instant audio confirmation using `pyttsx3` with Windows COM safety locks.
6. **Action Executors (`actions/`)**: Separate handlers for opening apps, termination, Google search, and time/date reports.

---

## Configuration (`config.yaml`)
AURA is fully configurable. You can add new apps and tune VAD thresholds inside `config.yaml`:
```yaml
apps:
  chrome:
    windows: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
  notepad:
    windows: "notepad.exe"
  calculator:
    windows: "calc.exe"

settings:
  whisper_model: "tiny"      # tiny, base, small
  device: "cpu"              # cpu, cuda (for Nvidia GPUs)
  compute_type: "float32"    # float32, int8 (int8 is faster on CPU)
  vad_threshold: 0.015       # Minimum RMS energy to trigger speaking state
  silence_duration: 1.2      # Silence duration in seconds before processing phrase
  tts_rate: 175              # Speech confirmation speed (words per minute)
```

---

## Commands to Use
- **App Control**:
  - *"hey luffy open chrome"* / *"luffy launch notepad"*
  - *"luffy close chrome"* / *"luffy terminate notepad"*
- **Search**:
  - *"luffy search for space exploration on google"*
  - *"hey luffy google how to write python code"*
- **System Info**:
  - *"luffy what's the time"* / *"hey luffy tell me the time"*
  - *"luffy what's today's date"* / *"luffy what is the date"*
- **Assistant Control (Voice Toggles)**:
  - *"luffy start listening"* / *"start listening"* -> Toggles the assistant from standby into active command listening mode.
  - *"luffy stop listening"* / *"stop listening"* / *"go to sleep"* -> Toggles the assistant back to standby mode, where it ignores all commands except *"luffy start listening"*.
  - *Note: The physical UI button remains active and behaves as a manual override to flip between Active and Standby modes at any time.*

---

## Installation & Setup

### 1. Prerequisites
- **Python 3.11+** installed.
- Working built-in or external **Microphone** set as the default system recording device.

### 2. Install Packages
Run the following command to install required dependencies:
```bash
pip install -r requirements.txt
```
*(Note: `sounddevice` comes pre-packaged with precompiled PortAudio DLLs for Windows, so no complex C++ compiler setup is required.)*

### 3. Run the App
Launch the main script:
```bash
python main.py
```

### 4. First Run Note
On the very first launch, when you click **Start Listening**, AURA will automatically download the lightweight Whisper `tiny` model from Hugging Face (approx. 75MB) and cache it locally. Subsequent runs will start instantly.
