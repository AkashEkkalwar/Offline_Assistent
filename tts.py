import sys
import threading

_tts_lock = threading.Lock()

def speak(text, rate=175):
    """
    Speaks the given text using pyttsx3.
    This runs synchronously to prevent the microphone from recording the assistant's own voice.
    """
    with _tts_lock:
        # On Windows, COM initialization is required if pyttsx3 is run in a background thread.
        # pyttsx3 uses pywin32 under the hood on Windows.
        if sys.platform == "win32":
            try:
                import pythoncom
                pythoncom.CoInitialize()
            except ImportError:
                pass
            except Exception:
                pass
                
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty('rate', rate)
            engine.say(text)
            engine.runAndWait()
            # Clean up the COM engine to prevent leaks/locks
            del engine
        except Exception as e:
            print(f"TTS engine error: {e}")
        finally:
            if sys.platform == "win32":
                try:
                    import pythoncom
                    pythoncom.CoUninitialize()
                except Exception:
                    pass
