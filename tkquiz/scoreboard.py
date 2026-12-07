from tkinter import messagebox, ttk

from tkquiz.base_window import AppWindow


class ScoreboardWindow(AppWindow):
    def __init__(self, master, storage):
        super().__init__(master, storage, "Scoreboard", "500x500", (400, 400))

        self.round_table = ttk.Treeview(
            self.body,
            columns=("set", "time"),
            show="headings",
            height=6,
            selectmode="browse",
        )
        self.round_table.heading("set", text="Question set")
        self.round_table.column("set", width=230, anchor="w")
        self.round_table.heading("time", text="Played at")
        self.round_table.column("time", width=160, anchor="w")
        self.round_table.pack(fill="x")
        self.round_table.bind("<<TreeviewSelect>>", self.show_ranking)

        buttons = ttk.Frame(self.body)
        buttons.pack(fill="x", pady=6)
        ttk.Button(
            buttons, text="Delete selected round", command=self.delete_round
        ).pack(side="right")

        self.rank_table = ttk.Treeview(
            self.body,
            columns=("rank", "name", "score"),
            show="headings",
            selectmode="browse",
        )
        self.rank_table.heading("rank", text="Rank")
        self.rank_table.column("rank", width=60, anchor="w")
        self.rank_table.heading("name", text="Player")
        self.rank_table.column("name", width=200, anchor="w")
        self.rank_table.heading("score", text="Score")
        self.rank_table.column("score", width=80, anchor="w")
        self.rank_table.pack(fill="both", expand=True, pady=(8, 0))

        self.refresh()

    def refresh(self):
        self.round_table.delete(*self.round_table.get_children())
        self.rank_table.delete(*self.rank_table.get_children())
        for played_round in self.storage.list_rounds():
            self.round_table.insert(
                "",
                "end",
                iid=str(played_round.id),
                values=(played_round.set_title, played_round.played_at),
            )
        children = self.round_table.get_children()
        if children:
            self.round_table.selection_set(children[0])
            self.round_table.focus(children[0])
            self.show_ranking()

    def selected_round(self):
        selection = self.round_table.selection()
        if not selection:
            return None
        wanted = int(selection[0])
        for played_round in self.storage.list_rounds():
            if played_round.id == wanted:
                return played_round
        return None

    def show_ranking(self, _event=None):
        self.rank_table.delete(*self.rank_table.get_children())
        played_round = self.selected_round()
        if played_round is None:
            return
        ranked = sorted(played_round.players, key=get_score, reverse=True)
        for rank, player in enumerate(ranked, start=1):
            self.rank_table.insert(
                "", "end", values=(rank, player.name, player.score)
            )

    def delete_round(self):
        played_round = self.selected_round()
        if played_round is None:
            messagebox.showinfo(
                "Scoreboard", "Select a round first", parent=self
            )
            return
        question = "Delete this round? This cannot be undone."
        if messagebox.askyesno("Delete round", question, parent=self):
            self.storage.delete_round(played_round.id)
            self.refresh()


def get_score(player):
    return player.score
