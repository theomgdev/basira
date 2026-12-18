"""Run from the repo with python -m tests_live.motion_window. No input events."""

import time
import tkinter as tk

from basira import auto

root = tk.Tk()
try:
    root.title("Basira motion fixture 3129")
    root.geometry("480x180+160+160")
    root.attributes("-topmost", True)
    pane = tk.Canvas(root, highlightthickness=0, bg="black")
    pane.pack(fill="both", expand=True)
    lamp = pane.create_rectangle(340, 30, 440, 158, fill="black")
    root.update()
    time.sleep(0.15)
    window = auto.wait_window(root.title(), required=True)
    motion = auto.motion(window, tile=16)
    for n in range(12):
        pane.itemconfigure(lamp, fill="white" if n % 2 else "black")
        root.update()
        time.sleep(0.04)
        motion.update()
    x, y, _, _ = window.client_rect
    assert motion.allows((x + 380, y + 80), "hot")
    assert motion.allows((x + 50, y + 80), "static")
    print("Hot area:", motion.focus("hot"))
    motion.show(0.25)
    time.sleep(0.45)
    root.geometry("480x180+250+160")
    root.update()
    motion.update()
    assert not motion.ready and motion.bounds == window.client_rect
    motion.sample(24, 0.02)
    assert motion.focus() is None
    print("Live motion, overlay, move and settle passed")
finally:
    auto.hide()
    root.destroy()
