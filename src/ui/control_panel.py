import queue
import tkinter as tk
from tkinter import ttk
from src.timer_logic import PresentationTimer, TimerState, TimerMode
from src.ui.display_window import DisplayWindow
from src.ui.color_picker import ColorPickerDialog

class ControlPanel(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.timer = PresentationTimer()
        self.display_window = None
        
        self.update_queue = queue.Queue()
        
        # Variables
        self.hour_var = tk.StringVar(value="00")
        self.min_var = tk.StringVar(value="10")
        self.sec_var = tk.StringVar(value="00")
        
        self.mode_var = tk.StringVar(value=TimerMode.COUNTDOWN.value)
        
        # Warnings (H, M, S for each)
        self.warn1_h = tk.StringVar(value="00")
        self.warn1_m = tk.StringVar(value="01")
        self.warn1_s = tk.StringVar(value="00")
        
        self.warn2_h = tk.StringVar(value="00")
        self.warn2_m = tk.StringVar(value="00")
        self.warn2_s = tk.StringVar(value="10")
        
        self.warn3_h = tk.StringVar(value="00")
        self.warn3_m = tk.StringVar(value="00")
        self.warn3_s = tk.StringVar(value="00")
        
        # Colors (Default)
        self.col_normal_fg = "#00ff00"
        self.col_normal_bg = "black"
        
        self.col_warn1_fg = "yellow"
        self.col_warn1_bg = "black"
        self.col_warn2_fg = "red"
        self.col_warn2_bg = "black"
        self.col_warn3_fg = "white"
        self.col_warn3_bg = "red"
        
        self.msg_var = tk.StringVar()
        
        self.create_widgets()
        self.timer.add_observer(self.update_preview)
        
        # Apply defaults
        self.apply_settings()
        
        # Start queue polling
        self.check_queue()
        
        # Auto-open display window on secondary screen
        self.after(500, self.open_display_window)

    def create_widgets(self):
        # --- Timer Settings ---
        settings_frame = ttk.LabelFrame(self, text="Timer Settings")
        settings_frame.pack(fill="x", pady=10)
        
        # Mode
        ttk.Label(settings_frame, text="Mode:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Radiobutton(settings_frame, text="Count Down", variable=self.mode_var, value=TimerMode.COUNTDOWN.value, command=self.on_mode_change).grid(row=0, column=1)
        ttk.Radiobutton(settings_frame, text="Count Up", variable=self.mode_var, value=TimerMode.COUNTUP.value, command=self.on_mode_change).grid(row=0, column=2)
        
        # Duration
        ttk.Label(settings_frame, text="Duration (HH:MM:SS):").grid(row=1, column=0, padx=5, pady=5)
        self.create_time_entry(settings_frame, self.hour_var, self.min_var, self.sec_var).grid(row=1, column=1, sticky="w")
        
        # Normal Color Pickers
        normal_color_frame = ttk.Frame(settings_frame)
        normal_color_frame.grid(row=1, column=2, sticky="w", padx=5)
        self.create_color_preview(normal_color_frame, "normal", "fg")
        self.create_color_preview(normal_color_frame, "normal", "bg")
        
        # Warnings
        self.create_warning_row(settings_frame, 2, "Warning 1:", self.warn1_h, self.warn1_m, self.warn1_s, 1)
        self.create_warning_row(settings_frame, 3, "Warning 2:", self.warn2_h, self.warn2_m, self.warn2_s, 2)
        self.create_warning_row(settings_frame, 4, "Warning 3:", self.warn3_h, self.warn3_m, self.warn3_s, 3)
        
        ttk.Button(settings_frame, text="Apply Settings", command=self.apply_settings).grid(row=5, column=0, columnspan=4, pady=10)

        # --- Controls ---
        control_frame = ttk.LabelFrame(self, text="Controls")
        control_frame.pack(fill="x", pady=10)
        
        # Main Buttons
        btn_box = ttk.Frame(control_frame)
        btn_box.pack(fill="x", pady=5)
        self.start_btn = ttk.Button(btn_box, text="Start", command=self.timer.start)
        self.start_btn.pack(side="left", padx=5, expand=True)
        self.stop_btn = ttk.Button(btn_box, text="Pause", command=self.timer.pause)
        self.stop_btn.pack(side="left", padx=5, expand=True)
        self.reset_btn = ttk.Button(btn_box, text="Reset", command=self.timer.reset)
        self.reset_btn.pack(side="left", padx=5, expand=True)
        
        # Live Adjust & Display (Unified)
        live_frame = ttk.LabelFrame(control_frame, text="Live Control")
        live_frame.pack(fill="x", pady=5, padx=5)
        
        # Grid layout for H : M : S
        # Cols: 0(H), 1(:), 2(M), 3(:), 4(S)
        
        # --- Hours ---
        self.create_unit_column(live_frame, 0, "Hour", 3600, "lbl_h")
        
        # Separator
        ttk.Label(live_frame, text=":", font=("Helvetica", 30)).grid(row=2, column=1, padx=5)
        
        # --- Minutes ---
        self.create_unit_column(live_frame, 2, "Min", 60, "lbl_m")
        
        # Separator
        ttk.Label(live_frame, text=":", font=("Helvetica", 30)).grid(row=2, column=3, padx=5)
        
        # --- Seconds ---
        self.create_unit_column(live_frame, 4, "Sec", 1, "lbl_s")
        
        # Center columns
        live_frame.grid_columnconfigure(0, weight=1)
        live_frame.grid_columnconfigure(2, weight=1)
        live_frame.grid_columnconfigure(4, weight=1)

        # --- Message ---
        msg_frame = ttk.LabelFrame(self, text="Message")
        msg_frame.pack(fill="x", pady=10)
        
        ttk.Entry(msg_frame, textvariable=self.msg_var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(msg_frame, text="Send", command=self.send_message).pack(side="left", padx=5)
        ttk.Button(msg_frame, text="Clear", command=self.clear_message).pack(side="left", padx=5)

        # --- Display Window Control ---
        disp_frame = ttk.Frame(self)
        disp_frame.pack(fill="x", pady=20)
        ttk.Button(disp_frame, text="Open Display Window", command=self.open_display_window).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(disp_frame, text="Switch Screen", command=self.switch_screen).pack(side="left", fill="x", expand=True, padx=5)

    def create_unit_column(self, parent, col, label, seconds_per_unit, label_attr):
        # Row 0: +10
        ttk.Button(parent, text="+10", width=4, command=lambda: self.timer.adjust_time(10 * seconds_per_unit)).grid(row=0, column=col, pady=1)
        # Row 1: +1
        ttk.Button(parent, text="+1", width=4, command=lambda: self.timer.adjust_time(1 * seconds_per_unit)).grid(row=1, column=col, pady=1)
        
        # Row 2: Display Label
        lbl = tk.Label(parent, text="00", font=("Helvetica", 40, "bold"), width=2, bg="black", fg="#00ff00")
        lbl.grid(row=2, column=col, pady=5)
        setattr(self, label_attr, lbl)
        
        # Row 3: -1
        ttk.Button(parent, text="-1", width=4, command=lambda: self.timer.adjust_time(-1 * seconds_per_unit)).grid(row=3, column=col, pady=1)
        # Row 4: -10
        ttk.Button(parent, text="-10", width=4, command=lambda: self.timer.adjust_time(-10 * seconds_per_unit)).grid(row=4, column=col, pady=1)

    def create_time_entry(self, parent, h_var, m_var, s_var):
        frame = ttk.Frame(parent)
        
        vcmd = (self.register(self.validate_input), '%P')
        
        e_h = ttk.Entry(frame, textvariable=h_var, width=3, validate="key", validatecommand=vcmd)
        e_h.pack(side="left")
        e_h.bind("<FocusOut>", lambda e: self.sanitize_var(h_var))
        
        ttk.Label(frame, text=":").pack(side="left")
        
        e_m = ttk.Entry(frame, textvariable=m_var, width=3, validate="key", validatecommand=vcmd)
        e_m.pack(side="left")
        e_m.bind("<FocusOut>", lambda e: self.sanitize_var(m_var))
        
        ttk.Label(frame, text=":").pack(side="left")
        
        e_s = ttk.Entry(frame, textvariable=s_var, width=3, validate="key", validatecommand=vcmd)
        e_s.pack(side="left")
        e_s.bind("<FocusOut>", lambda e: self.sanitize_var(s_var))
        
        return frame

    def validate_input(self, new_value):
        # Allow empty (will be handled on focus out) or digits
        # Also allow full-width digits (will be converted later, but for typing we allow)
        if new_value == "":
            return True
        
        # Check if all characters are digits or full-width digits
        for char in new_value:
            if not (char.isdigit() or self.is_fullwidth_digit(char)):
                return False
        return True

    def is_fullwidth_digit(self, char):
        code = ord(char)
        return 0xFF10 <= code <= 0xFF19

    def sanitize_var(self, var):
        val = var.get()
        # Convert full-width to half-width
        new_val = ""
        for char in val:
            if self.is_fullwidth_digit(char):
                new_val += chr(ord(char) - 0xFEE0)
            elif char.isdigit():
                new_val += char
        
        # Remove spaces (though validation prevents them, pasting might not)
        new_val = new_val.strip()
        
        if not new_val:
            new_val = "00"
        
        # Pad with 0
        try:
            int_val = int(new_val)
            var.set(f"{int_val:02d}")
        except ValueError:
            var.set("00")
        
        self.apply_settings()

    def create_warning_row(self, parent, row, label, h_var, m_var, s_var, idx):
        ttk.Label(parent, text=label).grid(row=row, column=0, padx=5, pady=5)
        self.create_time_entry(parent, h_var, m_var, s_var).grid(row=row, column=1, sticky="w")
        
        # Color Preview/Pickers
        color_frame = ttk.Frame(parent)
        color_frame.grid(row=row, column=2, sticky="w", padx=5)
        
        # FG
        self.create_color_preview(color_frame, idx, "fg")
        # BG
        self.create_color_preview(color_frame, idx, "bg")

    def create_color_preview(self, parent, idx, type_):
        # type_ is "fg" or "bg"
        # Initial color
        attr_name = f"col_normal_{type_}" if idx == "normal" else f"col_warn{idx}_{type_}"
        color = getattr(self, attr_name)
        
        label_text = "TEXT" if type_ == "fg" else "BG"
        lbl = tk.Label(parent, text=label_text, font=("Arial", 8))
        lbl.pack(side="left", padx=2)
        
        canvas = tk.Canvas(parent, width=20, height=20, bg=color, relief="solid", borderwidth=1)
        canvas.pack(side="left", padx=2)
        
        # Store canvas reference to update later
        canvas_attr = f"canvas_normal_{type_}" if idx == "normal" else f"canvas_warn{idx}_{type_}"
        setattr(self, canvas_attr, canvas)
        
        # Bind click
        canvas.bind("<Button-1>", lambda e: self.open_color_picker(idx, type_))

    def open_color_picker(self, idx, type_):
        attr_name = f"col_normal_{type_}" if idx == "normal" else f"col_warn{idx}_{type_}"
        current_color = getattr(self, attr_name)
        ColorPickerDialog(self, current_color, f"Pick {idx} {type_.upper()}", 
                          lambda c: self.set_color(idx, type_, c))

    def set_color(self, idx, type_, color):
        attr_name = f"col_normal_{type_}" if idx == "normal" else f"col_warn{idx}_{type_}"
        setattr(self, attr_name, color)
        
        canvas_attr = f"canvas_normal_{type_}" if idx == "normal" else f"canvas_warn{idx}_{type_}"
        canvas = getattr(self, canvas_attr)
        canvas.config(bg=color)
        self.apply_settings()

    def on_mode_change(self):
        mode = TimerMode(self.mode_var.get())
        self.timer.set_mode(mode)
        self.apply_settings()

    def get_seconds(self, h_var, m_var, s_var):
        try:
            return int(h_var.get()) * 3600 + int(m_var.get()) * 60 + int(s_var.get())
        except ValueError:
            return 0

    def apply_settings(self):
        try:
            h = int(self.hour_var.get())
            m = int(self.min_var.get())
            s = int(self.sec_var.get())
            self.timer.set_duration(h, m, s)
            
            if self.display_window:
                w1 = self.get_seconds(self.warn1_h, self.warn1_m, self.warn1_s)
                w2 = self.get_seconds(self.warn2_h, self.warn2_m, self.warn2_s)
                w3 = self.get_seconds(self.warn3_h, self.warn3_m, self.warn3_s)
                
                self.display_window.set_thresholds(
                    w1, w2, w3,
                    self.col_warn1_fg, self.col_warn1_bg,
                    self.col_warn2_fg, self.col_warn2_bg,
                    self.col_warn3_fg, self.col_warn3_bg,
                    self.col_normal_fg, self.col_normal_bg
                )
                self.display_window.set_mode(TimerMode(self.mode_var.get()))
        except ValueError:
            pass 

    def open_display_window(self):
        if self.display_window is None or not tk.Toplevel.winfo_exists(self.display_window):
            self.display_window = DisplayWindow(self.master, self.timer)
            
            # Default to Secondary Screen (Simple)
            screen_width = self.master.winfo_screenwidth()
            target_x = screen_width
            self.display_window.geometry(f"+{target_x}+0")
            
            self.apply_settings()
        else:
            self.display_window.lift()

    def force_fullscreen_on_secondary(self):
        if self.display_window and tk.Toplevel.winfo_exists(self.display_window):
            self.display_window.attributes("-fullscreen", True)
            self.display_window.lift()
            self.display_window.focus_force()
        else:
            self.display_window.lift()

    def switch_screen(self):
        if self.display_window is None or not tk.Toplevel.winfo_exists(self.display_window):
            self.open_display_window()
        
        screen_width = self.master.winfo_screenwidth()
        current_x = self.display_window.winfo_x()
        
        # Toggle logic
        # If current_x is roughly 0 (Primary), move to Secondary (screen_width)
        # If current_x is roughly screen_width (Secondary), move to Primary (0)
        # We use a threshold because window managers might add offsets
        
        if current_x < screen_width // 2:
            # Move to Secondary
            new_x = screen_width
        else:
            # Move to Primary
            new_x = 0
            
        self.display_window.geometry(f"+{new_x}+0")
        self.display_window.attributes("-fullscreen", True)

    def send_message(self):
        if self.display_window:
            self.display_window.show_message(self.msg_var.get())

    def clear_message(self):
        self.msg_var.set("")
        if self.display_window:
            self.display_window.show_message("")

 

    # We need to modify __init__ and update_preview
    # But replace_file_content works on chunks.
    # Let's rewrite the end of the file where update_preview is, and add the queue logic.
    
    def update_preview(self, val, state):
        self.update_queue.put((val, state))

    def check_queue(self):
        try:
            while True:
                val, state = self.update_queue.get_nowait()
                
                # Update UI
                hours = int(val // 3600)
                minutes = int((val % 3600) // 60)
                seconds = int(val % 60)
                
                self.lbl_h.config(text=f"{hours:02d}")
                self.lbl_m.config(text=f"{minutes:02d}")
                self.lbl_s.config(text=f"{seconds:02d}")
                
                if state == TimerState.RUNNING:
                    self.start_btn.state(["disabled"])
                    self.stop_btn.state(["!disabled"])
                else:
                    self.start_btn.state(["!disabled"])
                    self.stop_btn.state(["disabled"])
        except queue.Empty:
            pass
        finally:
            self.after(100, self.check_queue)

    def on_close(self):
        pass
