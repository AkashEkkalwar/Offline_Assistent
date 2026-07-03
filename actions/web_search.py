import webbrowser
import urllib.parse

def execute(query, config=None, logger=None):
    """
    Searches the web for a given query in the default browser.
    """
    if not query:
        return False, "Search query is empty."
        
    encoded_query = urllib.parse.quote_plus(query)
    search_url = f"https://www.google.com/search?q={encoded_query}"
    
    if logger:
        logger(f"Opening browser for search: '{query}'")
        
    try:
        webbrowser.open(search_url)
        return True, f"Searching Google for {query}."
    except Exception as e:
        return False, f"Failed to perform search. Error: {str(e)}"
