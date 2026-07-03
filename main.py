import os
import yaml
import threading
import sys
from ui import VoiceAssistantUI
from stt import SpeechTranscriber
from listener import listen_loop

class AssistantState:
    def __init__(self):
        self.is_active = False

class VoiceAssistantApp:
    def __init__(self):
        self.config = self._load_config()
        self.transcriber = None
        self.listener_thread = None
        self.stop_event = None
        self.state = None
        
        # Initialize UI with callback hooks
        self.ui = VoiceAssistantUI(
            toggle_callback=self.handle_toggle,
            close_callback=self.handle_close
        )

    def _load_config(self):
        """Loads configuration from config.yaml, falling back to defaults if not found."""
        config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    return yaml.safe_load(f)
            except Exception as e:
                print(f"Error loading config.yaml: {e}. Using defaults.")
        
        # Fallback defaults
        return {
            "apps": {
                "chrome": {"windows": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"},
                "notepad": {"windows": "notepad.exe"},
                "calculator": {"windows": "calc.exe"}
            },
            "settings": {
                "whisper_model": "tiny",
                "device": "cpu",
                "compute_type": "float32",
                "vad_threshold": 0.015,
                "silence_duration": 1.2,
                "tts_rate": 175
            }
        }

    def handle_toggle(self, is_active):
        """
        Handles manual toggle clicks from the UI button.
        Controls the active state of the listener loop.
        """
        if self.state:
            self.state.is_active = is_active
            if is_active:
                self.ui.safe_append_log("Listening mode manually activated.")
                self.ui.safe_update_status("Listening...", "listening")
            else:
                self.ui.safe_append_log("Listening mode manually deactivated (Standby).")
                self.ui.safe_update_status("Standby (Say 'luffy start listening')", "idle")
        return True

    def start_background_assistant(self):
        """
        Background worker that initializes the Whisper model and
        runs the audio listening loop.
        """
        try:
            self.ui.safe_update_status("Loading model...", "thinking")
            # Lazy initialize Speech-To-Text model so the window displays immediately
            if self.transcriber is None:
                settings = self.config.get("settings", {})
                self.transcriber = SpeechTranscriber(
                    model_size=settings.get("whisper_model", "tiny"),
                    device=settings.get("device", "cpu"),
                    compute_type=settings.get("compute_type", "float32"),
                    logger=self.ui.safe_append_log
                )
            
            listen_loop(
                self.stop_event,
                self.config,
                self.transcriber,
                self.state,
                self.ui.safe_update_status,
                self.ui.safe_append_log,
                self.ui.safe_toggle_state
            )
        except Exception as e:
            self.ui.safe_append_log(f"Fatal error starting assistant: {e}")
            self.ui.safe_update_status("Init Error", "error")

    def _stop_listening(self):
        """Signals the background listener thread to stop and waits for it to exit."""
        if self.stop_event:
            self.stop_event.set()
        if self.listener_thread:
            self.listener_thread.join(timeout=2.0)
            self.listener_thread = None
        self.stop_event = None

    def handle_close(self):
        """Cleanup handler when the user closes the window."""
        print("Closing application. Cleaning up thread and releasing mic...")
        self._stop_listening()

    def run(self):
        # Initialize state
        self.state = AssistantState()
        
        # Initial greeting logs
        self.ui.safe_append_log("Welcome to AURA Voice Assistant (Luffy mode).")
        self.ui.safe_append_log("Initializing audio background stream...")
        
        # Start the background listener thread immediately on launch
        self.stop_event = threading.Event()
        self.listener_thread = threading.Thread(
            target=self.start_background_assistant,
            daemon=True
        )
        self.listener_thread.start()
        
        # Run Tkinter mainloop
        self.ui.run()

if __name__ == "__main__":
    app = VoiceAssistantApp()
    app.run()
