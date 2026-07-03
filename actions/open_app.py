import os
import sys
import subprocess
import platform

def execute(app_name, config, logger=None):
    """
    Launches an application by looking up its path in the config.
    """
    os_name = platform.system().lower()
    # Normalize Windows OS name matching
    if os_name == "windows":
        os_key = "windows"
    elif os_name == "darwin":
        os_key = "mac"
    else:
        os_key = "linux"

    apps_config = config.get("apps", {})
    
    # Try direct lookup
    app_info = apps_config.get(app_name)
    if not app_info:
        # Try a fuzzy check or fallback to the app_name itself
        if logger:
            logger(f"App '{app_name}' not configured in config.yaml. Trying to launch it directly.")
        app_path = app_name
    else:
        app_path = app_info.get(os_key)
        if not app_path:
            return False, f"Application {app_name} is not configured for {os_name}."

    # Handle URL applications (e.g., youtube, whatsapp web)
    if app_path.startswith("http://") or app_path.startswith("https://"):
        if logger:
            logger(f"Opening web app {app_name}: {app_path}")
        import webbrowser
        try:
            webbrowser.open(app_path)
            return True, f"Opening {app_name}."
        except Exception as e:
            return False, f"Failed to open web app {app_name}. Error: {str(e)}"

    if logger:
        logger(f"Launching {app_name} from path: {app_path}")

    try:
        if os_name == "windows":
            # os.startfile is excellent for Windows (handles shortcuts, URI schemes, etc.)
            os.startfile(app_path)
        else:
            # Unix-like launch
            subprocess.Popen([app_path] if not isinstance(app_path, str) else app_path, shell=True)
        return True, f"Opening {app_name}."
    except Exception as e:
        # Fallback to shell run
        try:
            subprocess.Popen(app_path, shell=True)
            return True, f"Opening {app_name}."
        except Exception as ex:
            return False, f"Failed to open {app_name}. Error: {str(ex)}"
