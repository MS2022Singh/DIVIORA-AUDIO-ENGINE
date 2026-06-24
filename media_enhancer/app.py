import tkinter as tk
from tkinter import filedialog
import os
from process import process_file

# global params
params = {
    "bass": 1.2,
    "clarity": 1.1,
    "width": 1.2,
    "depth": 1.1
}

def process_audio():
    input_path = filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
    if not input_path:
        return

    output_path = os.path.join(os.path.dirname(input_path), "output.wav")

    process_file(
        input_path,
        output_path,
        bass=params["bass"],
        clarity=params["clarity"],
        width=params["width"],
        depth=params["depth"]
    )

    print("DONE:", output_path)


def update_param(name, value):
    params[name] = float(value)


root = tk.Tk()
root.title("DIVIORA Media Enhancer")
root.geometry("400x300")

# sliders
tk.Label(root, text="Bass").pack()
tk.Scale(root, from_=0.5, to=2.0, resolution=0.1,
         orient="horizontal",
         command=lambda v: update_param("bass", v)).pack()

tk.Label(root, text="Clarity").pack()
tk.Scale(root, from_=0.5, to=2.0, resolution=0.1,
         orient="horizontal",
         command=lambda v: update_param("clarity", v)).pack()

tk.Label(root, text="Width").pack()
tk.Scale(root, from_=0.5, to=2.0, resolution=0.1,
         orient="horizontal",
         command=lambda v: update_param("width", v)).pack()

tk.Label(root, text="Depth").pack()
tk.Scale(root, from_=0.5, to=2.0, resolution=0.1,
         orient="horizontal",
         command=lambda v: update_param("depth", v)).pack()

tk.Button(root, text="Process Audio", command=process_audio).pack(pady=20)

root.mainloop()