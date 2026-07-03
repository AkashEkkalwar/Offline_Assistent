import re
from rapidfuzz import process, fuzz
from actions import open_app, close_app, web_search, system_info

def clean_text(text):
    """
    Cleans punctuation and double spaces.
    """
    text = text.lower().strip()
    text = re.sub(r'[^\w\s]', '', text)
    return ' '.join(text.split())

def match_command(text, config, logger=None):
    """
    Parses the voice command text and routes it to the corresponding action handler.
    Requires wake word 'luffy' to be spoken before executing commands.
    Returns (success, message, should_stop)
    """
    cleaned = clean_text(text)
    if not cleaned:
        return False, "I didn't catch that.", False

    if logger:
        logger(f"Parsing cleaned text: '{cleaned}'")

    # 1. Check for stop listening commands (High priority - allowed without wake word for quick shutdown)
    stop_phrases = ["stop listening", "go to sleep", "turn off", "deactivate", "stop assistant", "exit assistant", "goodbye"]
    best_stop_match = process.extractOne(cleaned, stop_phrases, scorer=fuzz.WRatio)
    if best_stop_match and best_stop_match[1] >= 85:
        return True, "Stopping listening mode.", True

    # 2. Check for wake word at the beginning of the command
    wake_match = re.match(r'^(?:hey\s+luffy|hi\s+luffy|luffy)\b\s*(.*)$', cleaned)
    if not wake_match:
        if logger:
            logger(f"Ignored: '{cleaned}' (missing wake word 'luffy')")
        return False, None, False

    command_text = wake_match.group(1).strip()

    # 3. If user only said the wake word, give a friendly acknowledgment
    if not command_text:
        return True, "Yes?", False

    # 3a. Check for Friendly Conversation / Chit-Chat
    greetings_keys = ["hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening", "yo", "hii", "hi there", "hello there"]
    status_keys = ["how are you", "how is it going", "hows it going", "how are you doing", "how do you do", "how are you luffy"]
    thanks_keys = ["thank you", "thanks", "thank you very much", "appreciate it", "thanks luffy"]
    identity_keys = ["who are you", "what is your name", "whats your name", "who is this", "tell me about yourself"]
    help_keys = ["what can you do", "help me", "help", "what are your features", "what commands do you support", "commands"]
    joke_keys = ["tell me a joke", "say a joke", "tell a joke", "make me laugh", "joke"]
    quote_keys = ["inspire me", "give me a quote", "tell me a story", "tell a story", "motivate me"]
    creator_keys = ["who created you", "who is your creator", "who made you", "who is your father", "who programmed you"]
    philosophy_keys = ["what do you think about ai", "are you smart", "meaning of life", "do you think", "what is the meaning of life"]

    # Match greetings
    best_greet_match = process.extractOne(command_text, greetings_keys, scorer=fuzz.ratio)
    if (best_greet_match and best_greet_match[1] >= 75) or command_text in greetings_keys:
        from actions import chitchat
        success, msg = chitchat.execute("greeting", config, logger)
        return success, msg, False

    # Match status queries
    best_status_match = process.extractOne(command_text, status_keys, scorer=fuzz.ratio)
    if best_status_match and best_status_match[1] >= 75:
        from actions import chitchat
        success, msg = chitchat.execute("status", config, logger)
        return success, msg, False

    # Match jokes
    if any(k in command_text for k in ["joke", "laugh"]):
        from actions import chitchat
        success, msg = chitchat.execute("joke", config, logger)
        return success, msg, False

    # Match quotes
    if any(k in command_text for k in ["quote", "inspire", "story", "motivate"]):
        from actions import chitchat
        success, msg = chitchat.execute("quote", config, logger)
        return success, msg, False

    # Match creator
    if any(k in command_text for k in ["created", "creator", "made you", "programmed"]):
        from actions import chitchat
        success, msg = chitchat.execute("creator", config, logger)
        return success, msg, False

    # Match identity
    best_identity_match = process.extractOne(command_text, identity_keys, scorer=fuzz.ratio)
    if best_identity_match and best_identity_match[1] >= 75:
        from actions import chitchat
        success, msg = chitchat.execute("identity", config, logger)
        return success, msg, False

    # Match thanks
    best_thanks_match = process.extractOne(command_text, thanks_keys, scorer=fuzz.ratio)
    if best_thanks_match and best_thanks_match[1] >= 75:
        from actions import chitchat
        success, msg = chitchat.execute("thanks", config, logger)
        return success, msg, False

    # Match philosophy
    if any(k in command_text for k in ["think about ai", "are you smart", "meaning of life", "do you think"]):
        from actions import chitchat
        success, msg = chitchat.execute("philosophy", config, logger)
        return success, msg, False

    # Match help
    best_help_match = process.extractOne(command_text, help_keys, scorer=fuzz.ratio)
    if best_help_match and best_help_match[1] >= 75:
        from actions import chitchat
        success, msg = chitchat.execute("help", config, logger)
        return success, msg, False

    # 4. Check for Open App (e.g., "open chrome", "launch google chrome")
    # Matches words: open, launch, start, run
    open_match = re.search(r'\b(?:open|launch|start|run)\s+(.+)$', command_text)
    if open_match:
        target_app = open_match.group(1).strip()
        matched_app = find_configured_app(target_app, config)
        if matched_app:
            success, msg = open_app.execute(matched_app, config, logger)
            return success, msg, False
        else:
            # Fallback to launch the raw target string
            success, msg = open_app.execute(target_app, config, logger)
            return success, msg, False

    # 5. Check for Close App (e.g., "close notepad", "kill chrome")
    # Matches words: close, terminate, exit, kill, stop
    close_match = re.search(r'\b(?:close|terminate|exit|kill|stop)\s+(.+)$', command_text)
    if close_match:
        target_app = close_match.group(1).strip()
        matched_app = find_configured_app(target_app, config)
        if matched_app:
            success, msg = close_app.execute(matched_app, config, logger)
            return success, msg, False
        else:
            # Fallback to close the raw target string
            success, msg = close_app.execute(target_app, config, logger)
            return success, msg, False

    # 5a. Check for Sleep Mode (e.g., "activate sleepmode", "sleep mode", "go to sleep mode")
    sleep_phrases = ["activate sleepmode", "sleep mode", "go to sleep mode", "suspend computer", "put pc to sleep", "activate sleep mode"]
    best_sleep_match = process.extractOne(command_text, sleep_phrases, scorer=fuzz.WRatio)
    if best_sleep_match and best_sleep_match[1] >= 85:
        from actions import sleep_mode
        success, msg = sleep_mode.execute(config, logger)
        return success, msg, False

    # 5b. Check for Play Music / Songs (e.g., "play songs", "play bohemian rhapsody")
    play_match = re.search(r'\b(?:play)\s+(.+)$', command_text)
    if play_match:
        target = play_match.group(1).strip()
        if target in ["songs", "music", "song", "a song"]:
            # If the user specifically asks to play "a song", open a default YouTube music stream
            if target == "a song":
                import webbrowser
                try:
                    url = "https://www.youtube.com/watch?v=jfKfPfyJRdk"  # Lofi Girl stream
                    webbrowser.open(url)
                    return True, "Playing a song on YouTube for you, Akash.", False
                except Exception as e:
                    return False, f"Failed to play song. Error: {str(e)}", False
            
            # For general music, try Spotify, then fallback to YouTube Music
            matched_app = find_configured_app("spotify", config)
            if matched_app:
                success, msg = open_app.execute(matched_app, config, logger)
                return success, msg, False
            else:
                import webbrowser
                try:
                    webbrowser.open("https://music.youtube.com")
                    return True, "Opening YouTube Music.", False
                except Exception as e:
                    return False, f"Failed to play music. Error: {str(e)}", False
        else:
            # Play a specific song name on YouTube
            import webbrowser
            import urllib.parse
            if logger:
                logger(f"Searching YouTube for song: '{target}'")
            encoded = urllib.parse.quote_plus(target)
            url = f"https://www.youtube.com/results?search_query={encoded}"
            try:
                webbrowser.open(url)
                return True, f"Playing {target} on YouTube.", False
            except Exception as e:
                return False, f"Failed to play song. Error: {str(e)}", False

    # 6. Check for Web Search (evaluated before Time/Date to prevent overlaps with "google X")
    # Patterns: "search for X on google", "search google for X", "search for X", "google X"
    search_match = re.search(
        r'(?:search for|search google for|google|search)\s+(.+?)(?:\s+on google)?$', 
        command_text
    )
    if search_match:
        query = search_match.group(1).strip()
        if query and query not in ["google", "search"]:
            success, msg = web_search.execute(query, config, logger)
            return success, msg, False

    # 7. Check for Time/Date commands (using fuzzy matching against template queries)
    time_phrases = ["whats the time", "what time is it", "tell me the time", "current time", "the time", "time"]
    date_phrases = ["whats the date", "what is todays date", "tell me the date", "current date", "todays date", "date today", "what is the date", "whats todays date", "date"]
    
    best_time_match = process.extractOne(command_text, time_phrases, scorer=fuzz.WRatio)
    best_date_match = process.extractOne(command_text, date_phrases, scorer=fuzz.WRatio)
    
    # Check if either match is strong
    time_score = best_time_match[1] if best_time_match else 0
    date_score = best_date_match[1] if best_date_match else 0
    
    if max(time_score, date_score) >= 80:
        if date_score > time_score:
            success, msg = system_info.execute("date", config, logger)
            return success, msg, False
        else:
            success, msg = system_info.execute("time", config, logger)
            return success, msg, False

    # 8. Fallback Search - if sentence is reasonably long, treat it as a query
    words = command_text.split()
    if len(words) >= 2:
        if logger:
            logger(f"No direct match. Defaulting to web search: '{command_text}'")
        success, msg = web_search.execute(command_text, config, logger)
        return success, f"I couldn't match a command. {msg}", False

    return False, "Command not recognized. Please try again.", False

def find_configured_app(target_name, config):
    """
    Fuzzy-matches a spoken target name against configured applications.
    Returns the config key of the app if a good match is found, otherwise None.
    """
    apps = config.get("apps", {})
    if not apps:
        return None
        
    app_keys = list(apps.keys())
    best_match = process.extractOne(target_name, app_keys, scorer=fuzz.WRatio)
    if best_match and best_match[1] >= 75:
        return best_match[0]
    return None
