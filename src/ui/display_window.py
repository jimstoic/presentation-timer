import queue
import tkinter as tk
from src.timer_logic import TimerState, TimerMode

class DisplayWindow(tk.Toplevel):
    def __init__(self, master, timer):
        super().__init__(master)
        self.timer = timer
        self.title("Presentation Timer - Display")
        self.geometry("800x600")
        self.configure(bg="black")
        
        self.update_queue = queue.Queue()
        
        # State for blinking
        self.blink_state = False
        self.blink_job = None
        
        # Thresholds (default)
        self.warn1_sec = 60
        self.warn2_sec = 10
        self.warn3_sec = 0
        
        # Colors (default)
        self.col_warn1_fg = "yellow"
        self.col_warn1_bg = "black"
        self.col_warn2_fg = "red"
        self.col_warn2_bg = "black"
        self.col_warn3_fg = "white"
        self.col_warn3_bg = "red"
        
        self.col_normal_fg = "white"
        self.col_normal_bg = "black"
        
        self.mode = TimerMode.COUNTDOWN
        
        self.setup_ui()
        self.timer.add_observer(self.update_display)
        
        # Bind keys for fullscreen
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)
        self.bind("<Destroy>", self.on_destroy)
        self.attributes("-fullscreen", False)
        
        # Start queue polling
        self.check_queue()

    def on_destroy(self, event):
        # Only handle the destroy event for the window itself, not children
        if event.widget == self:
            self.timer.remove_observer(self.update_display)
            self.stop_blinking()

    def setup_ui(self):
        self.time_label = tk.Label(self, text="00:00:00", font=("Helvetica", 200, "bold"), bg="black", fg="white")
        self.time_label.place(relx=0.5, rely=0.5, anchor="center")

        self.message_label = tk.Label(self, text="", font=("Helvetica", 60, "bold"), bg="black", fg="white")
        self.message_label.place(relx=0.5, rely=0.8, anchor="center")

    def toggle_fullscreen(self, event=None):
        is_fullscreen = self.attributes("-fullscreen")
        self.attributes("-fullscreen", not is_fullscreen)

    def exit_fullscreen(self, event=None):
        self.attributes("-fullscreen", False)

    def set_thresholds(self, w1, w2, w3, w1_fg, w1_bg, w2_fg, w2_bg, w3_fg, w3_bg, norm_fg="white", norm_bg="black"):
        self.warn1_sec = w1
        self.warn2_sec = w2
        self.warn3_sec = w3
        
        self.col_warn1_fg = w1_fg
        self.col_warn1_bg = w1_bg
        self.col_warn2_fg = w2_fg
        self.col_warn2_bg = w2_bg
        self.col_warn3_fg = w3_fg
        self.col_warn3_bg = w3_bg
        
        self.col_normal_fg = norm_fg
        self.col_normal_bg = norm_bg

    def set_mode(self, mode):
        self.mode = mode

    def show_message(self, text):
        self.message_label.config(text=text)

    def update_display(self, val, state):
        self.update_queue.put((val, state))

    def check_queue(self):
        try:
            while True:
                val, state = self.update_queue.get_nowait()
                
                # val is remaining (Countdown) or elapsed (Countup)
                hours = int(val // 3600)
                minutes = int((val % 3600) // 60)
                seconds = int(val % 60)
                time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
                
                # Determine color
                fg_color = self.col_normal_fg
                bg_color = self.col_normal_bg
                
                if state == TimerState.FINISHED:
                    if not self.blink_job:
                        self.start_blinking()
                    return
                else:
                    self.stop_blinking()
                    
                    is_warn3 = False
                    is_warn2 = False
                    is_warn1 = False
                    
                    if self.mode == TimerMode.COUNTDOWN:
                        if val <= self.warn3_sec:
                            is_warn3 = True
                        elif val <= self.warn2_sec:
                            is_warn2 = True
                        elif val <= self.warn1_sec:
                            is_warn1 = True
                    else:
                        if self.warn3_sec > 0 and val >= self.warn3_sec:
                            is_warn3 = True
                        elif self.warn2_sec > 0 and val >= self.warn2_sec:
                            is_warn2 = True
                        elif self.warn1_sec > 0 and val >= self.warn1_sec:
                            is_warn1 = True

                    if is_warn3:
                        fg_color = self.col_warn3_fg
                        bg_color = self.col_warn3_bg
                    elif is_warn2:
                        fg_color = self.col_warn2_fg
                        bg_color = self.col_warn2_bg
                    elif is_warn1:
                        fg_color = self.col_warn1_fg
                        bg_color = self.col_warn1_bg
                
                self.time_label.config(text=time_str, fg=fg_color, bg=bg_color)
                self.message_label.config(bg=bg_color)
                self.configure(bg=bg_color)
                
        except queue.Empty:
            pass
        finally:
            self.after(100, self.check_queue)

    def start_blinking(self):
        if self.blink_job:
            return
        self._blink()

    def stop_blinking(self):
        if self.blink_job:
            self.after_cancel(self.blink_job)
            self.blink_job = None
            
        if self.winfo_exists():
            self.configure(bg="black")
            self.time_label.config(bg="black", fg="red") 
            self.message_label.config(bg="black") 

    def _blink(self):
        current_bg = self.cget("bg")
        new_bg = "red" if current_bg == "black" else "black"
        new_fg = "black" if new_bg == "red" else "red"
        
        self.configure(bg=new_bg)
        self.time_label.config(bg=new_bg, fg=new_fg)
        self.message_label.config(bg=new_bg)
        
        # Schedule next blink
        self.blink_job = self.after(500, self._blink)
