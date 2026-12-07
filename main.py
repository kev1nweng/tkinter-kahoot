import tkinter as tk
from tkinter import ttk

from tkquiz.builder_window import BuilderWindow
from tkquiz.scoreboard import ScoreboardWindow
from tkquiz.storage import Storage


class App:
    def __init__(self, root):
        self.root = root
        self.storage = Storage()
        self.windows = {}
        self.root.title("tkquiz")
        self.root.geometry("380x230")
        frame = ttk.Frame(root, padding=16)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="tkquiz - quiz builder and timed play").pack(
            anchor="w", pady=(0, 12)
        )
        ttk.Button(frame, text="Builder", command=self.open_builder).pack(
            fill="x", pady=4
        )
        ttk.Button(
            frame, text="Scoreboard", command=self.open_scoreboard
        ).pack(fill="x", pady=4)
        ttk.Button(frame, text="Quit", command=self.close).pack(
            fill="x", pady=(16, 0)
        )
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def open_window(self, key, factory):
        existing = self.windows.get(key)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return existing
        window = factory()
        self.windows[key] = window
        return window

    def open_builder(self):
        self.open_window(
            "builder", lambda: BuilderWindow(self.root, self.storage)
        )

    def open_scoreboard(self):
        window = self.open_window(
            "scoreboard", lambda: ScoreboardWindow(self.root, self.storage)
        )
        window.refresh()

    def close(self):
        self.storage.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
