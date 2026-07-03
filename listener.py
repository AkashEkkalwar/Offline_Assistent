import queue
import time
import numpy as np
import sounddevice as sd
from tts import speak
from commands import match_command

def listen_loop(stop_event, config, transcriber, state, status_cb, log_cb, update_ui_cb):
    """
    Main background loop that captures audio, performs VAD, transcribes, 
    and handles active/standby states.
    """
    settings = config.get("settings", {})
    vad_threshold = settings.get("vad_threshold", 0.015)
    silence_duration = settings.get("silence_duration", 1.2)
    sample_rate = 16000
    chunk_size = 1600  # 100ms chunks at 16000Hz
    
    # Audio capture queue
    audio_queue = queue.Queue()
    
    def audio_callback(indata, frames, time, status):
        """Callback from sounddevice on incoming audio chunk."""
        if status:
            print(f"Audio status: {status}")
        audio_queue.put(indata.copy())

    # Calculate silence buffer size (number of chunks)
    silence_chunks_limit = int(silence_duration / 0.1)
    
    # VAD states
    STATE_SILENT = 0
    STATE_SPEAKING = 1
    
    current_state = STATE_SILENT
    speech_buffer = []
    pre_roll_buffer = queue.Queue(maxsize=5)  # Store last 500ms of audio
    silence_counter = 0
    
    log_cb("Microphone stream starting...")
    if state.is_active:
        status_cb("Listening...", "listening")
    else:
        status_cb("Standby (Say 'luffy start listening')", "idle")
    
    try:
        # Open microphone stream
        with sd.InputStream(
            samplerate=sample_rate,
            channels=1,
            dtype='float32',
            callback=audio_callback
        ):
            log_cb("Microphone active. System ready.")
            
            while not stop_event.is_set():
                try:
                    # Non-blocking get from queue
                    chunk = audio_queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                
                # Calculate RMS energy of the chunk
                rms = np.sqrt(np.mean(chunk**2))
                
                if current_state == STATE_SILENT:
                    # Update pre-roll buffer
                    if pre_roll_buffer.full():
                        try:
                            pre_roll_buffer.get_nowait()
                        except queue.Empty:
                            pass
                    pre_roll_buffer.put(chunk)
                    
                    # Check if speaking starts
                    if rms > vad_threshold:
                        current_state = STATE_SPEAKING
                        # Populate speech buffer with pre-roll context
                        speech_buffer = list(pre_roll_buffer.queue)
                        silence_counter = 0
                        status_cb("Recording...", "recording")
                
                elif current_state == STATE_SPEAKING:
                    speech_buffer.append(chunk)
                    
                    if rms < vad_threshold:
                        silence_counter += 1
                    else:
                        silence_counter = 0
                        
                    # Check if user stopped speaking or maximum duration reached (15 seconds)
                    max_duration_reached = len(speech_buffer) >= 150  # 15 seconds
                    
                    if silence_counter >= silence_chunks_limit or max_duration_reached:
                        # User has finished speaking or hit limit
                        status_cb("Processing...", "thinking")
                        
                        # Concatenate and flatten buffer
                        audio_data = np.concatenate(speech_buffer, axis=0).flatten()
                        
                        # Reset states
                        current_state = STATE_SILENT
                        speech_buffer = []
                        pre_roll_buffer.queue.clear()
                        silence_counter = 0
                        
                        # Skip processing if phrase is too short (less than 0.5s - likely noise/clicks)
                        if len(audio_data) < sample_rate * 0.5:
                            if state.is_active:
                                status_cb("Listening...", "listening")
                            else:
                                status_cb("Standby (Say 'luffy start listening')", "idle")
                            continue
                            
                        # Perform Speech-To-Text
                        try:
                            text = transcriber.transcribe(audio_data)
                            if text:
                                cleaned_lower = text.lower().strip()
                                
                                if state.is_active:
                                    # 1. Active Listening Mode: Process all commands
                                    # Check for voice command stop trigger
                                    is_stop_cmd = "luffy stop listening" in cleaned_lower or \
                                                  "stop listening" in cleaned_lower or \
                                                  "go to sleep" in cleaned_lower or \
                                                  "luffy go to sleep" in cleaned_lower
                                                  
                                    if is_stop_cmd:
                                        log_cb(f"Heard stop command: \"{text}\"")
                                        msg = "Stopping listening mode."
                                        log_cb(msg)
                                        status_cb("Speaking...", "speaking")
                                        speak(msg, rate=settings.get("tts_rate", 175))
                                        
                                        state.is_active = False
                                        update_ui_cb(False)
                                    else:
                                        log_cb(f"Heard: \"{text}\"")
                                        success, msg, should_stop = match_command(text, config, log_cb)
                                        
                                        if msg:
                                            log_cb(msg)
                                            # Voice response (TTS)
                                            status_cb("Speaking...", "speaking")
                                            speak(msg, rate=settings.get("tts_rate", 175))
                                        
                                        if should_stop:
                                            state.is_active = False
                                            update_ui_cb(False)
                                else:
                                    # 2. Standby Mode: Only check for activation command
                                    is_start_cmd = "luffy start listening" in cleaned_lower or \
                                                   ("luffy" in cleaned_lower and "start" in cleaned_lower and "list" in cleaned_lower)
                                    
                                    if is_start_cmd:
                                        log_cb(f"Heard activation command: \"{text}\"")
                                        msg = "Starting listening mode. Ready."
                                        log_cb(msg)
                                        status_cb("Speaking...", "speaking")
                                        speak(msg, rate=settings.get("tts_rate", 175))
                                        
                                        state.is_active = True
                                        update_ui_cb(True)
                                    # Otherwise, ignore silently in standby
                            else:
                                if not max_duration_reached:
                                    pass # Keep logs completely clean during silent standby
                        except Exception as e:
                            log_cb(f"Error processing speech: {str(e)}")
                            
                        # Flush the queue to prevent listening to self or processing delayed frames
                        while not audio_queue.empty():
                            try:
                                audio_queue.get_nowait()
                            except queue.Empty:
                                break
                                
                        if state.is_active:
                            status_cb("Listening...", "listening")
                        else:
                            status_cb("Standby (Say 'luffy start listening')", "idle")
                            
    except Exception as err:
        log_cb(f"Audio interface error: {str(err)}")
        status_cb("Mic Error", "error")
        update_ui_cb(False)
    finally:
        log_cb("Microphone stream closed.")
                        
    