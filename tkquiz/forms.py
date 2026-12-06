import tkinter as tk
from tkinter import ttk

from tkquiz.models import Question, QuestionSet
from tkquiz.rules import check_question, check_set


class Form(ttk.Frame):
    """Shared layout: labelled rows plus an error line at the bottom."""

    def __init__(self, master):
        super().__init__(master)
        self.columnconfigure(1, weight=1)
        self.row = 0
        self.error = tk.StringVar()

    def add_row(self, label, widget):
        ttk.Label(self, text=label).grid(
            row=self.row, column=0, sticky="w", padx=(0, 8), pady=2
        )
        widget.grid(row=self.row, column=1, sticky="ew", pady=2)
        self.row += 1
        return widget

    def add_error_line(self):
        ttk.Label(self, textvariable=self.error, foreground="red").grid(
            row=99, column=0, columnspan=2, sticky="w", pady=(6, 0)
        )

    def show_problems(self, problems):
        self.error.set("; ".join(problems))
        return not problems


class SetForm(Form):
    def __init__(self, master, question_set: QuestionSet | None = None):
        super().__init__(master)
        self.title_var = tk.StringVar()
        self.time_var = tk.StringVar(value="20")
        self.add_row("Title", ttk.Entry(self, textvariable=self.title_var))
        self.add_row(
            "Time limit (s)",
            ttk.Spinbox(self, from_=1, to=600, textvariable=self.time_var),
        )
        self.add_error_line()
        self.set_id = None
        if question_set:
            self.fill(question_set)

    def fill(self, question_set: QuestionSet):
        self.set_id = question_set.id
        self.title_var.set(question_set.title)
        self.time_var.set(str(question_set.time_limit))

    def value(self) -> QuestionSet | None:
        """Return the entered set, or None and show the problems."""
        try:
            time_limit = int(self.time_var.get())
        except ValueError:
            self.show_problems(["the time limit must be a whole number"])
            return None
        question_set = QuestionSet(
            title=self.title_var.get().strip(),
            time_limit=time_limit,
            id=self.set_id,
        )
        if not self.show_problems(check_set(question_set)):
            return None
        return question_set


class QuestionForm(Form):
    def __init__(self, master, set_id: int, question: Question | None = None):
        super().__init__(master)
        self.set_id = set_id
        self.question_id = None
        self.prompt_var = tk.StringVar()
        self.option_vars = [tk.StringVar() for _ in range(4)]
        self.correct_var = tk.IntVar(value=0)
        self.add_row("Prompt", ttk.Entry(self, textvariable=self.prompt_var))
        for i, var in enumerate(self.option_vars):
            line = ttk.Frame(self)
            line.columnconfigure(1, weight=1)
            ttk.Radiobutton(
                line, variable=self.correct_var, value=i
            ).grid(row=0, column=0)
            ttk.Entry(line, textvariable=var).grid(
                row=0, column=1, sticky="ew"
            )
            self.add_row(f"Option {i + 1}", line)
        ttk.Label(self, text="Select the radio next to the correct option.").grid(
            row=self.row, column=0, columnspan=2, sticky="w"
        )
        self.row += 1
        self.add_error_line()
        if question:
            self.fill(question)

    def fill(self, question: Question):
        self.question_id = question.id
        self.prompt_var.set(question.prompt)
        for var, text in zip(self.option_vars, question.options):
            var.set(text)
        self.correct_var.set(question.correct_index)

    def value(self) -> Question | None:
        question = Question(
            set_id=self.set_id,
            prompt=self.prompt_var.get().strip(),
            options=[var.get().strip() for var in self.option_vars],
            correct_index=self.correct_var.get(),
            id=self.question_id,
        )
        if not self.show_problems(check_question(question)):
            return None
        return question
