import tkinter as tk
from tkinter import scrolledtext
import sys

class VoiceAssistantUI:
    def __init__(self, toggle_callback, close_callback):
        """
        toggle_callback: func(is_active) -> returns bool (whether transition succeeded)
        close_callback: func() -> cleanup hook
        """
        self.toggle_callback = toggle_callback
        self.close_callback = close_callback
        self.is_active = False

        # Root Window Setup
        self.root = tk.Tk()
        self.root.title("AURA Voice Assistant")
        self.root.geometry("450x550")
        self.root.configure(bg="#121214")
        self.root.resizable(False, False)
        
        # Color Palette
        self.colors = {
            "bg": "#121214",
            "card": "#1c1c1e",
            "text": "#e5e5ea",
            "muted": "#8e8e93",
            "listening": "#30d158",
            "thinking": "#ff9f0a",
            "speaking": "#64d2ff",
            "idle": "#3a3a3c",
            "error": "#ff453a",
            "btn_off": "#2c2c2e",
            "btn_on": "#ff453a",
            "btn_off_hover": "#3a3a3c",
            "btn_on_hover": "#ff6961"
        }
        
        # Setup UI Elements
        self._build_ui()
        
        # Intercept window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        # 1. Title bar (Custom-like styling)
        title_frame = tk.Frame(self.root, bg=self.colors["bg"], pady=15)
        title_frame.pack(fill="x")
        
        title_label = tk.Label(
            title_frame, 
            text="AURA", 
            font=("Segoe UI", 22, "bold"), 
            fg=self.colors["text"], 
            bg=self.colors["bg"]
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame, 
            text="Offline Desktop Assistant", 
            font=("Segoe UI", 10), 
            fg=self.colors["muted"], 
            bg=self.colors["bg"]
        )
        subtitle_label.pack()

        # 2. Status Card
        self.status_frame = tk.Frame(
            self.root, 
            bg=self.colors["card"], 
            highlightbackground=self.colors["idle"], 
            highlightthickness=1,
            bd=0
        )
        self.status_frame.pack(pady=10, padx=25, fill="x")
        
        self.status_dot = tk.Label(
            self.status_frame, 
            text="●", 
            font=("Segoe UI", 16), 
            fg=self.colors["muted"], 
            bg=self.colors["card"],
            padx=10,
            pady=10
        )
        self.status_dot.pack(side="left")
        
        self.status_text = tk.Label(
            self.status_frame, 
            text="Offline / Idle", 
            font=("Segoe UI", 12, "bold"), 
            fg=self.colors["muted"], 
            bg=self.colors["card"]
        )
        self.status_text.pack(side="left", fill="both", expand=True, anchor="w")

        # 3. Log Terminal Panel
        log_label = tk.Label(
            self.root, 
            text="ACTIVITY LOG", 
            font=("Segoe UI", 8, "bold"), 
            fg=self.colors["muted"], 
            bg=self.colors["bg"]
        )
        log_label.pack(anchor="w", padx=25, pady=(15, 2))
        
        self.log_area = scrolledtext.ScrolledText(
            self.root,
            font=("Consolas", 9),
            bg="#0c0c0e",
            fg="#c7c7cc",
            insertbackground="white",
            bd=0,
            highlightthickness=1,
            highlightbackground="#1c1c1e",
            padx=10,
            pady=10,
            height=12
        )
        self.log_area.pack(fill="x", padx=25)
        self.log_area.configure(state='disabled')

        # 4. Large Control Toggle Button
        self.btn_frame = tk.Frame(self.root, bg=self.colors["bg"], pady=25)
        self.btn_frame.pack(fill="x")
        
        self.toggle_btn = tk.Button(
            self.btn_frame,
            text="START LISTENING",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["btn_off"],
            fg=self.colors["text"],
            activebackground=self.colors["btn_off_hover"],
            activeforeground=self.colors["text"],
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._on_toggle_click
        )
        self.toggle_btn.pack(ipady=5)
        
        # Hover events
        self.toggle_btn.bind("<Enter>", self._on_btn_enter)
        self.toggle_btn.bind("<Leave>", self._on_btn_leave)

    def _on_btn_enter(self, event):
        if self.is_active:
            self.toggle_btn.configure(bg=self.colors["btn_on_hover"])
        else:
            self.toggle_btn.configure(bg=self.colors["btn_off_hover"])

    def _on_btn_leave(self, event):
        if self.is_active:
            self.toggle_btn.configure(bg=self.colors["btn_on"])
        else:
            self.toggle_btn.configure(bg=self.colors["btn_off"])

    def _on_toggle_click(self):
        # Trigger parent callback to handle thread start/stop
        success = self.toggle_callback(not self.is_active)
        if success:
            self.is_active = not self.is_active
            self._update_button_ui()

    def _update_button_ui(self):
        if self.is_active:
            self.toggle_btn.configure(
                text="STOP LISTENING",
                bg=self.colors["btn_on"],
                activebackground=self.colors["btn_on_hover"]
            )
        else:
            self.toggle_btn.configure(
                text="START LISTENING",
                bg=self.colors["btn_off"],
                activebackground=self.colors["btn_off_hover"]
            )

    # Thread-Safe External Accessors
    def safe_update_status(self, text, state_type):
        self.root.after(0, self._update_status, text, state_type)

    def safe_append_log(self, message):
        self.root.after(0, self._append_log, message)

    def safe_toggle_state(self, is_active):
        self.root.after(0, self._set_active_state, is_active)

    # Internal UI updates
    def _update_status(self, text, state_type):
        color = self.colors.get(state_type, self.colors["muted"])
        self.status_dot.configure(fg=color)
        self.status_text.configure(text=text, fg=color)
        self.status_frame.configure(highlightbackground=color)

    def _append_log(self, message):
        self.log_area.configure(state='normal')
        self.log_area.insert(tk.END, f"[{self._get_time_str()}] {message}\n")
        self.log_area.see(tk.END)
        self.log_area.configure(state='disabled')

    def _set_active_state(self, is_active):
        self.is_active = is_active
        self._update_button_ui()
        if is_active:
            self._update_status("Listening...", "listening")
        else:
            self._update_status("Standby (Say 'luffy start listening')", "idle")

    def _get_time_str(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")

    def _on_close(self):
        # Call cleanup hook first
        self.close_callback()
        self.root.destroy()
        sys.exit(0)

    def run(self):
        self.root.mainloop()
