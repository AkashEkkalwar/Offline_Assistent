import os
from faster_whisper import WhisperModel

class SpeechTranscriber:
    def __init__(self, model_size="tiny", device="cpu", compute_type="float32", logger=None):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.logger = logger
        self.model = None

    def load_model(self):
        """
        Lazily loads the Whisper model into memory if it isn't already.
        """
        if self.model is None:
            if self.logger:
                self.logger(f"Loading Whisper model '{self.model_size}' on {self.device} ({self.compute_type})...")
            
            # Avoid huggingface hub warnings/errors if offline or not needed
            os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
            
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            if self.logger:
                self.logger("Whisper model loaded successfully.")

    def transcribe(self, audio_array):
        """
        Transcribes a 1D float32 numpy array of audio (sampled at 16000Hz).
        """
        self.load_model()
        
        if self.logger:
            self.logger("Transcribing audio...")
            
        segments, info = self.model.transcribe(
            audio_array,
            beam_size=3,
            language="en",
            vad_filter=False  # Disabled since we implement VAD in listener.py
        )
        
        transcription_list = []
        for segment in segments:
            transcription_list.append(segment.text)
            
        text = " ".join(transcription_list).strip()
        
        if self.logger:
            self.logger(f"Transcribed: '{text}' (Language: {info.language}, probability: {info.language_probability:.2f})")
            
        return text
