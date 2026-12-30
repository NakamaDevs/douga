"""A small card film that uses each scene of the kit. All text is example text.

Run `python3 demo.py`, then `python3 scripts/setup.py` from the repository
root, then `npx hyperframes check styles/card-film/demo`.
"""
import json
import sys
from pathlib import Path
from kit import Film

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "demo"
RETIME = json.loads((OUT / "retime.json").read_text()) if (OUT / "retime.json").exists() else {}

GREEN = "#04744f"
f = Film("Shelf demo", "Example: not a real product", GREEN, retime=RETIME)
f.hook("Five reading lists.", "Which book is next?", ["list 1", "list 2", "list 3", "list 4", "list 5"], 4.8)
f.logo("Shelf", "One shelf for every book.")
f.cards("See each book.", [("The Long Winter", "Page 120 of 300", "reading", "b"), ("Bread at Home", "Not started", "next", "a"), ("A Year of Birds", "Page 290 of 300", "almost done", "g")], 5.4)
f.idea("Add a book.", "Which book do you want to read?", "A short history of the bicycle", "Add to shelf", 6)
f.steps("Follow your progress.", "You only read.", ["Added", "Started", "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4", "Notes", "Finished"], 3, 6.4, "reads")
f.ask("You decide.", "Shelf has a question", "Start the next book?", ("Yes, start it", "It is the next on your list."), ("Not now", "Ask again tomorrow."), 5.6)
f.cards("Keep a list.", [("Read this month", "", "in list", "", "done"), ("Read this year", "", "in list", "", "done")], 5.4, "Shelf counts it.")
f.big("Less looking.", "More reading.", 3.2)
f.logo("Shelf", "Example text for the card film.", "example.com/shelf", 4, True)
f.write(OUT)
