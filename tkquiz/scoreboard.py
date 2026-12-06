from tkinter import ttk
from tkinter import messagebox

from tkquiz.base_window import AppWindow


class ScoreboardWindow(AppWindow):
    def __init__(self, master, storage):
        super().__init__(master, storage, "Scoreboard", "500x500", (400, 400))

        self.round_table = ttk.Treeview(self.body, columns=("set", "time"), show="headings", height=6)
        self.round_table.heading("set", text="Question set")
        self.round_table.heading("time", text="Played at")
        self.round_table.pack(fill="x")

        ttk.Button(self.body, text="Show ranking", command=self.show_ranking).pack(anchor="w", pady=5)
        ttk.Button(self.body, text="Delete selected round", command=self.delete_round).pack(anchor="e")

        self.rank_table = ttk.Treeview(self.body, columns=("rank", "name", "score"), show="headings")
        self.rank_table.heading("rank", text="Rank")
        self.rank_table.heading("name", text="Player")
        self.rank_table.heading("score", text="Score")
        self.rank_table.column("rank", width=60)
        self.rank_table.column("name", width=200)
        self.rank_table.column("score", width=80)
        self.rank_table.pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        for row in self.round_table.get_children():
            self.round_table.delete(row)
        for row in self.rank_table.get_children():
            self.rank_table.delete(row)

        self.rounds = self.storage.list_rounds()
        for i in range(len(self.rounds)):
            r = self.rounds[i]
            self.round_table.insert("", "end", iid=str(i), values=(r.set_title, r.played_at))

        if len(self.rounds) > 0:
            self.round_table.selection_set("0")
            self.show_ranking()

    def show_ranking(self):
        for row in self.rank_table.get_children():
            self.rank_table.delete(row)

        selected = self.round_table.selection()
        if len(selected) == 0:
            messagebox.showinfo("Scoreboard", "Please select a round first.")
            return
        r = self.rounds[int(selected[0])]

        ranked = sorted(r.players, key=get_score, reverse=True)

        rank = 1
        for p in ranked:
            self.rank_table.insert("", "end", values=(rank, p.name, p.score))
            rank = rank + 1

    def delete_round(self):
        selected = self.round_table.selection()
        if len(selected) == 0:
            messagebox.showinfo("Scoreboard", "Please select a round first.")
            return
        r = self.rounds[int(selected[0])]

        answer = messagebox.askyesno("Delete round", "Delete this round? This cannot be undone.")
        if answer:
            self.storage.delete_round(r.id)
            self.refresh()


def get_score(player):
    return player.score