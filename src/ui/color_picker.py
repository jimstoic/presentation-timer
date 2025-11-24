import tkinter as tk
from tkinter import ttk, colorchooser

class ColorPickerDialog(tk.Toplevel):
    def __init__(self, master, initial_color, title="Pick Color", on_select=None):
        super().__init__(master)
        self.title(title)
        self.geometry("350x450")
        self.resizable(False, False)
        self.on_select = on_select
        self.selected_color = initial_color
        
        self.create_widgets()
        
        # Center the dialog
        self.transient(master)
        self.grab_set()
        
    def create_widgets(self):
        # Preview
        self.preview_frame = tk.Frame(self, bg=self.selected_color, height=60, relief="sunken", borderwidth=2)
        self.preview_frame.pack(fill="x", padx=20, pady=20)
        
        # HEX Entry
        hex_frame = ttk.Frame(self)
        hex_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(hex_frame, text="HEX:").pack(side="left")
        self.hex_var = tk.StringVar(value=self.selected_color)
        self.hex_var.trace_add("write", self.on_hex_change)
        ttk.Entry(hex_frame, textvariable=self.hex_var).pack(side="left", fill="x", expand=True, padx=5)
        
        # Presets
        ttk.Label(self, text="Presets:").pack(anchor="w", padx=20, pady=(10, 5))
        
        # Use tk.Frame for better control, and pack it with enough space
        preset_frame = tk.Frame(self)
        preset_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Requested: Red, Green, Blue, White, Black
        presets = [
            "#FF0000", "#00FF00", "#0000FF", "#FFFFFF", "#000000",
            "#FFFF00", "#00FFFF", "#FF00FF", "#FFA500", "#808080"
        ]
        
        for i, color in enumerate(presets):
            # Use Canvas for presets to ensure visibility on macOS
            btn = tk.Canvas(preset_frame, bg=color, width=30, height=30, relief="raised", borderwidth=2)
            btn.grid(row=i//5, column=i%5, padx=5, pady=5)
            btn.bind("<Button-1>", lambda e, c=color: self.set_color(c))
            
        # System Picker Button
        ttk.Button(self, text="System Picker...", command=self.open_system_picker).pack(pady=10)
        
        # Apply/Close
        btn_frame = ttk.Frame(self)
        btn_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        ttk.Button(btn_frame, text="Close", command=self.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Apply", command=self.confirm).pack(side="right", padx=5)

    def on_hex_change(self, *args):
        color = self.hex_var.get()
        if color.startswith("#") and len(color) == 7:
            try:
                self.preview_frame.config(bg=color)
                self.selected_color = color
            except:
                pass

    def set_color(self, color):
        print(f"DEBUG: Selected color {color}")
        self.selected_color = color
        self.hex_var.set(color)
        self.preview_frame.config(bg=color)

    def open_system_picker(self):
        color = colorchooser.askcolor(color=self.selected_color)[1]
        if color:
            self.set_color(color)

    def confirm(self):
        if self.on_select:
            self.on_select(self.selected_color)
        self.destroy()
