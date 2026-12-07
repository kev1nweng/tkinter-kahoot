import tkinter as tk
from tkinter import messagebox, ttk

from tkquiz.base_window import AppWindow
from tkquiz.forms import QuestionForm, SetForm
from tkquiz.play_window import PlayWindow
from tkquiz.session import QuizSession

DEFAULT_PLAYERS = "Player 1, Player 2, Player 3, Player 4"


class SetDialog(tk.Toplevel):
    def __init__(self, master, heading, on_save, question_set=None):
        super().__init__(master)
        self.title(heading)
        self.on_save = on_save
        self.form = SetForm(self, question_set)
        self.form.pack(fill="both", expand=True, padx=12, pady=12)
        row = ttk.Frame(self)
        row.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(row, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(row, text="Save", command=self.save).pack(
            side="right", padx=6
        )
        self.transient(master)
        self.grab_set()

    def save(self):
        value = self.form.value()
        if value is None:
            return
        self.on_save(value)
        self.destroy()


class QuestionDialog(tk.Toplevel):
    def __init__(self, master, heading, set_id, on_save, question=None):
        super().__init__(master)
        self.title(heading)
        self.on_save = on_save
        self.form = QuestionForm(self, set_id, question)
        self.form.pack(fill="both", expand=True, padx=12, pady=12)
        row = ttk.Frame(self)
        row.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(row, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(row, text="Save", command=self.save).pack(
            side="right", padx=6
        )
        self.transient(master)
        self.grab_set()

    def save(self):
        value = self.form.value()
        if value is None:
            return
        self.on_save(value)
        self.destroy()


class PlayerDialog(tk.Toplevel):
    def __init__(self, master, on_start):
        super().__init__(master)
        self.title("Players")
        self.on_start = on_start
        self.names_var = tk.StringVar(value=DEFAULT_PLAYERS)
        self.error = tk.StringVar()
        ttk.Label(self, text="Comma separated player names").pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        ttk.Entry(self, textvariable=self.names_var, width=44).pack(
            fill="x", padx=12
        )
        ttk.Label(self, textvariable=self.error).pack(
            anchor="w", padx=12, pady=(4, 0)
        )
        row = ttk.Frame(self)
        row.pack(fill="x", padx=12, pady=12)
        ttk.Button(row, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(row, text="Start", command=self.start).pack(
            side="right", padx=6
        )
        self.transient(master)
        self.grab_set()

    def start(self):
        names = []
        for part in self.names_var.get().split(","):
            name = part.strip()
            if name:
                names.append(name)
        if not names:
            self.error.set("Enter at least one name")
            return
        self.on_start(names)
        self.destroy()


class BuilderWindow(AppWindow):
    def __init__(self, master, storage):
        super().__init__(
            master, storage, "tkquiz Builder", "1000x580", (780, 460)
        )
        panes = ttk.Frame(self.body)
        panes.pack(fill="both", expand=True)
        panes.columnconfigure(0, weight=2, uniform="pane")
        panes.columnconfigure(1, weight=3, uniform="pane")
        panes.rowconfigure(0, weight=1)
        self.sets_frame = ttk.Frame(panes)
        self.sets_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.questions_frame = ttk.Frame(panes)
        self.questions_frame.grid(row=0, column=1, sticky="nsew")

        self.build_sets()
        self.build_questions()
        self.refresh_sets()

    def build_sets(self):
        self.sets_tree = ttk.Treeview(
            self.sets_frame,
            columns=("title", "seconds", "questions"),
            show="headings",
            selectmode="browse",
        )
        for key, label, width in (
            ("title", "Title", 240),
            ("seconds", "Seconds", 80),
            ("questions", "Questions", 90),
        ):
            self.sets_tree.heading(key, text=label)
            self.sets_tree.column(key, width=width, anchor="w")
        self.sets_tree.pack(fill="both", expand=True)
        self.sets_tree.bind("<<TreeviewSelect>>", self.on_set_selected)

        row = ttk.Frame(self.sets_frame)
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="New", command=self.new_set).pack(side="left")
        ttk.Button(row, text="Edit", command=self.edit_set).pack(
            side="left", padx=6
        )
        ttk.Button(row, text="Delete", command=self.delete_set).pack(
            side="left"
        )
        ttk.Button(row, text="Play", command=self.play_set).pack(side="right")

    def build_questions(self):
        self.questions_title = tk.StringVar(value="No set selected")
        ttk.Label(
            self.questions_frame, textvariable=self.questions_title
        ).pack(anchor="w")
        self.questions_tree = ttk.Treeview(
            self.questions_frame,
            columns=("question", "answer"),
            show="headings",
            selectmode="browse",
        )
        self.questions_tree.heading("question", text="Question")
        self.questions_tree.column("question", width=420, anchor="w")
        self.questions_tree.heading("answer", text="Answer")
        self.questions_tree.column("answer", width=80, anchor="w")
        self.questions_tree.pack(fill="both", expand=True, pady=(4, 0))

        row = ttk.Frame(self.questions_frame)
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="New", command=self.new_question).pack(
            side="left"
        )
        ttk.Button(row, text="Edit", command=self.edit_question).pack(
            side="left", padx=6
        )
        ttk.Button(row, text="Delete", command=self.delete_question).pack(
            side="left"
        )

    def refresh_sets(self):
        self.sets_tree.delete(*self.sets_tree.get_children())
        for question_set in self.storage.list_sets():
            count = len(self.storage.list_questions(question_set.id))
            self.sets_tree.insert(
                "",
                "end",
                iid=str(question_set.id),
                values=(question_set.title, question_set.time_limit, count),
            )
        children = self.sets_tree.get_children()
        if children:
            self.sets_tree.selection_set(children[0])
            self.sets_tree.focus(children[0])
        self.refresh_questions()

    def refresh_questions(self):
        self.questions_tree.delete(*self.questions_tree.get_children())
        question_set = self.current_set()
        if question_set is None:
            self.questions_title.set("No set selected")
            return
        heading = f"{question_set.title} ({question_set.time_limit}s)"
        self.questions_title.set(heading)
        questions = self.storage.list_questions(question_set.id)
        for number, question in enumerate(questions, start=1):
            answer = "ABCD"[question.correct_index]
            self.questions_tree.insert(
                "",
                "end",
                iid=str(question.id),
                values=(f"{number}. {question.prompt}", answer),
            )

    def current_set(self):
        selection = self.sets_tree.selection()
        if not selection:
            return None
        return self.storage.get_set(int(selection[0]))

    def current_question(self):
        question_set = self.current_set()
        selection = self.questions_tree.selection()
        if question_set is None or not selection:
            return None
        wanted = int(selection[0])
        for question in self.storage.list_questions(question_set.id):
            if question.id == wanted:
                return question
        return None

    def on_set_selected(self, _event):
        self.refresh_questions()

    def new_set(self):
        SetDialog(self, "New set", self.create_set)

    def create_set(self, value):
        self.storage.add_set(value.title, value.time_limit)
        self.refresh_sets()

    def edit_set(self):
        question_set = self.current_set()
        if question_set is None:
            messagebox.showinfo("Builder", "Select a set first", parent=self)
            return
        SetDialog(
            self,
            "Edit set",
            lambda value: self.update_set(question_set.id, value),
            question_set,
        )

    def update_set(self, set_id, value):
        self.storage.update_set(set_id, value.title, value.time_limit)
        self.refresh_sets()

    def delete_set(self):
        question_set = self.current_set()
        if question_set is None:
            messagebox.showinfo("Builder", "Select a set first", parent=self)
            return
        question = "Delete the set and all of its questions?"
        if messagebox.askyesno("Delete set", question, parent=self):
            self.storage.delete_set(question_set.id)
            self.refresh_sets()

    def new_question(self):
        question_set = self.current_set()
        if question_set is None:
            messagebox.showinfo("Builder", "Select a set first", parent=self)
            return
        QuestionDialog(
            self, "New question", question_set.id, self.create_question
        )

    def create_question(self, value):
        self.storage.add_question(value)
        self.refresh_sets()

    def edit_question(self):
        question = self.current_question()
        question_set = self.current_set()
        if question is None or question_set is None:
            messagebox.showinfo(
                "Builder", "Select a question first", parent=self
            )
            return
        QuestionDialog(
            self,
            "Edit question",
            question_set.id,
            self.update_question,
            question,
        )

    def update_question(self, value):
        self.storage.update_question(value)
        self.refresh_sets()

    def delete_question(self):
        question = self.current_question()
        if question is None:
            messagebox.showinfo(
                "Builder", "Select a question first", parent=self
            )
            return
        if messagebox.askyesno("Delete question", "Delete it?", parent=self):
            self.storage.delete_question(question.id)
            self.refresh_sets()

    def play_set(self):
        question_set = self.current_set()
        if question_set is None:
            messagebox.showinfo("Builder", "Select a set first", parent=self)
            return
        questions = self.storage.list_questions(question_set.id)
        if not questions:
            messagebox.showinfo(
                "Builder", "This set has no questions", parent=self
            )
            return
        PlayerDialog(
            self, lambda names: self.start_play(question_set, questions, names)
        )

    def start_play(self, question_set, questions, names):
        session = QuizSession(question_set, questions, names)
        PlayWindow(self.master, self.storage, session)
