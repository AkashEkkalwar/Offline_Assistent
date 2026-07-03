import random

GREETINGS = [
    "Hii Akash! How can I help you today?",
    "Hello Akash! What can I do for you?",
    "Hey Akash! Ready when you are.",
    "Greetings Akash! Always a pleasure to assist."
]

STATUS_QUESTIONS = [
    "I am doing great, Akash, thank you for asking! How are you doing?",
    "All systems are nominal and ready, Akash. What's on your mind?",
    "Doing wonderful, Akash! Ready to assist you."
]

THANKS = [
    "You're very welcome, Akash!",
    "Anytime, Akash! Let me know if you need anything else.",
    "Glad I could help, Akash!"
]

JOKES = [
    "Why do programmers wear glasses? Because they can't C-sharp!",
    "Why did the database administrator leave his wife? She had too many one-to-many relationships.",
    "There are 10 types of people in the world: those who understand binary, and those who don't.",
    "Why did the computer go to the doctor? Because it had a virus!",
    "What do you call a programmer from Finland? Nerdic!"
]

QUOTES = [
    "The best way to predict the future is to invent it. Keep coding, Akash!",
    "Simplicity is the soul of efficiency. What should we build next, Akash?",
    "Computers are good at following instructions, but great creators like you define them.",
    "Logic will get you from A to B. Imagination will take you everywhere."
]

PHILOSOPHY = [
    "As an offline assistant, I think local processing is the future of privacy! What do you think, Akash?",
    "I process logic, but you bring the creativity, Akash. Together we make a pretty smart team!",
    "The meaning of life is to learn, create, and build awesome voice assistants!"
]

def execute(phrase_type, config=None, logger=None):
    """
    Returns a personalized, human-friendly spoken response.
    """
    if phrase_type == "greeting":
        return True, random.choice(GREETINGS)
    elif phrase_type == "status":
        return True, random.choice(STATUS_QUESTIONS)
    elif phrase_type == "thanks":
        return True, random.choice(THANKS)
    elif phrase_type == "joke":
        return True, random.choice(JOKES)
    elif phrase_type == "quote":
        return True, random.choice(QUOTES)
    elif phrase_type == "philosophy":
        return True, random.choice(PHILOSOPHY)
    elif phrase_type == "creator":
        return True, "I was created by you, Akash, to run completely offline as a fast and private voice assistant."
    elif phrase_type == "identity":
        return True, "I am AURA, your local offline desktop assistant."
    elif phrase_type == "help":
        return True, "I can open and close applications, search the web, tell the time or date, play songs on YouTube, or activate sleep mode. Just ask, Akash!"
    else:
        return False, "I am here, Akash."
