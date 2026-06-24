import tkinter as tk
from tkinter import ttk
import threading
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from live_engine import run

settings = {
    "bass": 1.0,
    "clarity": 1.0,
    "width": 1.0,
    "depth": 1.0,
    "eq": [0]*8
}

running = False

def start_engine():
    global running
    if running:
        return
    running = True

    threading.Thread(target=lambda: run(settings), daemon=True).start()
    status.config(text="🟢 Running")

def stop_engine():
    global running
    running = False
    status.config(text="🔴 Stopped")

def update(k,v):
    settings[k]=float(v)

root = tk.Tk()
root.title("DIVIORA Audio Engine")

status = tk.Label(root,text="🔴 Stopped")
status.pack()

def slider(label,key):
    tk.Label(root,text=label).pack()
    s=ttk.Scale(root,from_=0,to=3,command=lambda v:update(key,v))
    s.pack()

slider("Bass","bass")
slider("Clarity","clarity")

tk.Button(root,text="Start",command=start_engine).pack()
tk.Button(root,text="Stop",command=stop_engine).pack()

root.mainloop()