import platform
import subprocess
import time
import threading

def _suspend_system():
    # Wait for the voice confirmation (TTS) to complete before putting PC to sleep
    time.sleep(3.0)
    os_name = platform.system().lower()
    try:
        if os_name == "windows":
            # PowerShell command is robust and avoids waking immediately
            cmd = "powershell -Command \"Add-Type -Assembly 'System.Windows.Forms'; [System.Windows.Forms.Application]::SetSuspendState('Suspend', $false, $false);\""
            subprocess.run(cmd, shell=True)
        elif os_name == "darwin":
            subprocess.run(["pmset", "sleepnow"])
        else:
            subprocess.run(["systemctl", "suspend"])
    except Exception as e:
        print(f"Error suspending system: {e}")

def execute(config=None, logger=None):
    """
    Spawns a thread to put the system to sleep after a delay.
    """
    if logger:
        logger("Activating system sleep mode...")
        
    t = threading.Thread(target=_suspend_system, daemon=True)
    t.start()
    return True, "Activating sleep mode. Good night."
