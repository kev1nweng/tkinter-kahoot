import tkinter as tk
from datetime import datetime
from tkinter import ttk

from tkquiz.base_window import AppWindow
from tkquiz.session import QuizSession

COLORS = ["#e21b3c", "#1368ce", "#d89e00", "#26890c"]


class PlayWindow(AppWindow):
    def __init__(self, master, storage, session: QuizSession):
        super().__init__(master, storage, "Play", "720x480", (560, 400))
        self.session = session
        self.remaining = 0
        self.timer_job = None
        self.saved = False
        self.locked = False

        top = ttk.Frame(self.body)
        top.pack(fill="x")
        self.progress_var = tk.StringVar()
        self.timer_var = tk.StringVar()
        ttk.Label(
            top, textvariable=self.timer_var, font=("", 18, "bold")
        ).pack(side="right")
        ttk.Label(top, textvariable=self.progress_var, wraplength=440).pack(
            side="left"
        )

        self.prompt_var = tk.StringVar()
        ttk.Label(
            self.body,
            textvariable=self.prompt_var,
            font=("", 16, "bold"),
            wraplength=640,
            justify="center",
        ).pack(pady=12)

        grid = tk.Frame(self.body)
        grid.pack(fill="both", expand=True)
        grid.columnconfigure((0, 1), weight=1, uniform="o")
        grid.rowconfigure((0, 1), weight=1, uniform="o")
        self.buttons = []
        for i in range(4):
            button = tk.Label(
                grid,
                bg=COLORS[i],
                fg="white",
                font=("", 13, "bold"),
                wraplength=300,
                anchor="center",
                justify="center",
            )
            button.grid(
                row=i // 2, column=i % 2, sticky="nsew", padx=4, pady=4
            )
            button.bind("<Button-1>", lambda _e, i=i: self.choose(i))
            self.buttons.append(button)
            self.bind(f"<KeyPress-{i + 1}>", lambda _e, i=i: self.choose(i))

        self.status_var = tk.StringVar()
        ttk.Label(self.body, textvariable=self.status_var).pack(pady=(8, 0))
        self.score_var = tk.StringVar()
        ttk.Label(
            self.body,
            textvariable=self.score_var,
            wraplength=520,
            justify="center",
        ).pack()

        self.protocol("WM_DELETE_WINDOW", self.close)
        self.focus_force()
        self.show_turn()

    def show_turn(self):
        turn = self.session.current()
        if turn is None:
            self.show_results()
            return
        q = turn.question
        question_number = self.session.index() + 1
        total_questions = self.session.total_questions()
        self.progress_var.set(
            f"Question {question_number} / {total_questions} - {turn.player}"
        )
        self.prompt_var.set(q.prompt)
        self.locked = False
        for i, button in enumerate(self.buttons):
            button.config(text=f"{i + 1}. {q.options[i]}", bg=COLORS[i])
        self.status_var.set("")
        self.update_score()
        self.remaining = self.session.question_set.time_limit
        self.tick()

    def tick(self):
        self.timer_var.set(f"{self.remaining}s")
        if self.remaining <= 0:
            self.timer_job = None
            self.choose(None)
            return
        self.remaining -= 1
        self.timer_job = self.after(1000, self.tick)

    def stop_timer(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None

    def choose(self, index):
        if self.locked:
            return
        turn = self.session.current()
        if turn is None or turn.answered:
            return
        self.locked = True
        self.stop_timer()
        correct = self.session.answer(-1 if index is None else index)
        right = turn.question.correct_index
        for i, button in enumerate(self.buttons):
            if i != right:
                button.config(bg="#999999")
        if index is None:
            self.status_var.set("Time's up!")
        elif correct:
            self.status_var.set("Correct!")
        else:
            self.status_var.set("Wrong.")
        self.update_score()
        self.timer_job = self.after(2000, self.advance)

    def advance(self):
        self.timer_job = None
        self.session.advance()
        self.show_turn()

    def update_score(self):
        scores = self.session.scores()
        self.score_var.set(
            "  |  ".join(f"{player.name}: {player.score}" for player in scores)
        )

    def show_results(self):
        self.stop_timer()
        self.timer_var.set("")
        self.progress_var.set("Finished")
        scores = self.session.scores()
        ranked = sorted(scores, key=lambda player: -player.score)
        self.prompt_var.set(
            "\n".join(f"{player.name}: {player.score}" for player in ranked)
        )
        for button in self.buttons:
            button.grid_remove()
        self.status_var.set("Closing automatically")
        self.score_var.set("")
        if not self.saved and self.session.question_set.id is not None:
            played_at = datetime.now().isoformat(timespec="seconds")
            self.storage.save_round(self.session.to_round(played_at))
            self.saved = True
        self.timer_job = self.after(5000, self.close)

    def close(self):
        self.stop_timer()
        self.destroy()
