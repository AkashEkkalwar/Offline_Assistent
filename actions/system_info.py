from datetime import datetime

def execute(info_type, config=None, logger=None):
    """
    Returns system information like time or date.
    """
    now = datetime.now()
    
    if info_type == "time":
        # e.g., "10:35 PM"
        time_str = now.strftime("%I:%M %p")
        if time_str.startswith("0"):
            time_str = time_str[1:]
        msg = f"The time is {time_str}."
        if logger:
            logger(f"Time requested: {msg}")
        return True, msg
        
    elif info_type == "date":
        # e.g., "Thursday, July 2, 2026"
        day_str = now.strftime("%A, %B ")
        day_num = now.strftime("%d")
        if day_num.startswith("0"):
            day_num = day_num[1:]
        year_str = now.strftime(", %Y")
        
        # Add ordinal suffix
        day_int = int(day_num)
        if 11 <= day_int <= 13:
            suffix = "th"
        else:
            suffix = {1: "st", 2: "nd", 3: "rd"}.get(day_int % 10, "th")
            
        msg = f"Today is {day_str}{day_num}{suffix}{year_str}."
        if logger:
            logger(f"Date requested: {msg}")
        return True, msg
        
    else:
        return False, "Unknown system information requested."
