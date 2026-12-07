# tkquiz

A quiz builder with timed play, written in Tkinter.

## Running it

Python 3.11 or newer. Nothing needs installing.

```
python main.py
```

The first run creates `tkquiz.db` beside `main.py`. Deleting that file clears
every set, question and saved round.

## What it does

Builder keeps the sets and the questions inside them, with New, Edit and Delete
on both. Play runs a round from the selected set, one question at a time, with a
countdown on each question and turns rotating through the one to four players
named before the round starts. Keys 1 to 4 or the mouse pick an answer.
Scoreboard lists the finished rounds with their set title and time, shows the
ranking of the selected round, and deletes it.

## Data

`tkquiz.db` holds four tables, `sets`, `questions`, `rounds` and `players`. The
delete rules are described where the schema is defined, at the top of
`tkquiz/storage.py`.

## Code

Windows never run SQL, and `tkquiz/session.py` runs a round without importing
tkinter, so the round logic works without a window.

Storage, models, validation, session and builder: Xinyuan Weng.
Forms and play mode: Lanc Lei. Scoreboard: Wangchao Zhang.
