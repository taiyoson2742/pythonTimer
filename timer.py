#!/usr/bin/env python3
#written 12-3-26
import os
import redis
import math
import time
import tkinter as tk


class TimerApp:
    def __init__(self, root):
        self.root = root
        root.title("Timer")
        root.resizable(False, False)

        self.remaining = None  
        self.end_time = 0.0
        self.tick_job = None
        self.ring_job = None

        frame = tk.Frame(root, padx=24, pady=20)
        frame.pack()

        self.display = tk.Label(frame, font=("Ubuntu", 48, "bold"))
        self.display.grid(row=0, column=0, columnspan=4)
        self.text_color = self.display.cget("fg")

        self.minutes = tk.StringVar()
        self.seconds = tk.StringVar()
        self.inputs = []
        fields = [("Min", self.minutes, 999, "5"), ("Sec", self.seconds, 59, "0")]
        for i, (label, var, top, default) in enumerate(fields):
            tk.Label(frame, text=label).grid(row=1, column=i * 2, sticky="e")
            box = tk.Spinbox(frame, from_=0, to=top, width=5, textvariable=var)
            box.grid(row=1, column=i * 2 + 1, padx=4, pady=12)
            var.set(default)  
            self.inputs.append(box)
            
        saved = r.get("timer:last_minutes")
        if saved:
            self.minutes.set(saved)

        self.start_button = tk.Button(frame, text="Start", width=10, command=self.toggle)
        self.start_button.grid(row=2, column=0, columnspan=2)
        tk.Button(frame, text="Reset", width=10, command=self.reset).grid(
            row=2, column=2, columnspan=2
        )

        self.minutes.trace_add("write", self.preview)
        self.seconds.trace_add("write", self.preview)
        root.bind("<Return>", lambda event: self.toggle())
        self.preview()

    def read_input(self):
        try:
            minutes = int(self.minutes.get() or 0)
            seconds = int(self.seconds.get() or 0)
        except ValueError:
            return 0
        return max(minutes * 60 + seconds, 0)

    def show(self, total):
        minutes, seconds = divmod(total, 60)
        self.display.config(text=f"{minutes:02d}:{seconds:02d}", fg=self.text_color)

    def preview(self, *args):
        if self.remaining is None:
            self.show(self.read_input())

    def set_inputs(self, state):
        for box in self.inputs:
            box.config(state=state)

    def cancel_jobs(self):
        for job in (self.tick_job, self.ring_job):
            if job:
                self.root.after_cancel(job)
        self.tick_job = self.ring_job = None

    def toggle(self):
        if self.tick_job:  
            self.cancel_jobs()
            self.remaining = max(self.end_time - time.monotonic(), 0)
            self.start_button.config(text="Resume")
            return

        if self.remaining is None:  
            total = self.read_input()
            if total == 0:
                self.root.bell()
                return
            self.remaining = total

        self.cancel_jobs()  
        self.end_time = time.monotonic() + self.remaining
        self.set_inputs("disabled")
        self.start_button.config(text="Pause")
        self.tick()

    def tick(self):
        left = max(self.end_time - time.monotonic(), 0)
        self.show(math.ceil(left))
        if left > 0:
            self.tick_job = self.root.after(100, self.tick)
        else:
            self.finish()

    def finish(self):
        self.tick_job = None
        self.remaining = None
        self.set_inputs("normal")
        self.start_button.config(text="Start")
        self.display.config(text="Done!", fg="red")
        self.ring(5)

    def ring(self, times):
        if times > 0:
            self.root.bell()
            self.ring_job = self.root.after(500, self.ring, times - 1)

    def reset(self):
        self.cancel_jobs()
        self.remaining = None
        self.set_inputs("normal")
        self.start_button.config(text="Start")
        self.preview()
        self.r.set("timer:last_minutes", self.minutes.get())


if __name__ == "__main__":
    window = tk.Tk()
    TimerApp(window)
    window.mainloop()
