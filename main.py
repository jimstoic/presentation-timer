import tkinter as tk
from src.ui.control_panel import ControlPanel

def main():
    root = tk.Tk()
    root.title("Presentation Timer Control")
    
    # Set initial size but allow resizing
    root.geometry("600x850")  # Increased size to fit all controls
    
    app = ControlPanel(root)
    
    # Handle clean exit
    def on_closing():
        app.on_close()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
