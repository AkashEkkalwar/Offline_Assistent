import psutil
import platform

def execute(app_name, config, logger=None):
    """
    Finds and terminates running processes that match the application name.
    """
    terminated_count = 0
    os_name = platform.system().lower()
    
    # Try to map configuration name to process names if configured
    apps_config = config.get("apps", {})
    app_info = apps_config.get(app_name, {})
    
    target_names = [app_name.lower()]
    
    # If there's a path configured, extract the executable name
    if isinstance(app_info, dict):
        path_key = "windows" if os_name == "windows" else ("mac" if os_name == "darwin" else "linux")
        app_path = app_info.get(path_key)
        if app_path:
            filename = app_path.split("\\")[-1].split("/")[-1]
            if filename.lower() not in target_names:
                target_names.append(filename.lower())
                # also add without .exe if present
                if filename.lower().endswith(".exe"):
                    target_names.append(filename.lower()[:-4])

    # Also add standard variations (e.g., adding .exe on Windows)
    if os_name == "windows":
        for name in list(target_names):
            if not name.endswith(".exe"):
                target_names.append(f"{name}.exe")

    if logger:
        logger(f"Attempting to close processes matching: {target_names}")

    # Iterate through running processes
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            proc_name = proc.info['name'].lower()
            # Match if the process name is exactly or contains any of the target names
            if any(target in proc_name for target in target_names):
                proc.terminate()
                # Wait briefly or kill if terminate doesn't work
                try:
                    proc.wait(timeout=1.0)
                except psutil.TimeoutExpired:
                    proc.kill()
                terminated_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    if terminated_count > 0:
        return True, f"Closed {terminated_count} process(es) matching {app_name}."
    else:
        return False, f"Could not find any running processes matching {app_name}."
