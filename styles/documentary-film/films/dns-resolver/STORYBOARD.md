# Storyboard: how a web page finds its way

74.8 s, 19 lines, 4 chapters. The numbers in "Source" are the claims of
[FACTS.md](FACTS.md). `film.py` is the film.

**The question:** How does a name become a place?
**The one case:** a browser asks for `www.example.com`. It is an example.
**The object that changes:** a sheet of paper. It is a question, then a hint, then an
answer. Then it is a copy on a shelf, and then the copy is old.

## The map

| Place | What it means | Main picture |
|---|---|---|
| Home island | The browser of the viewer | A house and a person, in amber |
| Middle island | The resolver | An office, and a shelf with copies |
| Barrier on the middle island | The time to live | A dial that goes to zero, and an arm |
| North island | The root servers | A tower with 13 lamps |
| North-east island | The `.com` servers | A hall |
| East island | The `example.com` server | A house with the record on its wall |
| South island | The web servers | Two towers: the old address and the new address |
| Count island | The unit chart | One block for each question |

Each server has its own road to the resolver. There is no road from server to server,
because a server does not send the question on.

## Shots

| Time (s) | Shot | Camera | Picture | Narration | Source |
|---|---|---|---|---|---|
| 0.0 | Wide | Slow move in | All islands, large title | You type a name. The network needs an address. | 1 |
| 4.9 | Close-up | Still | Legend. The paper opens as an empty form | The browser asks: where is www.example.com? | 1 |
| 8.4 | Travel | Goes with the paper, with a dip | The paper rides to the resolver | It asks a resolver: a program that finds answers. | 2, 3 |
| 12.2 | Close-up | Still | The empty shelf | Its shelf is empty, so it must ask others. | 4 |
| 15.9 | Travel | To the tower | Chapter 2. The paper rides north | First stop: a root server. | 7 |
| 18.3 | Close-up | Still | 13 lamps. Line 1 of the form | It does not know. It points to the .com servers. | 5, 8 |
| 23.0 | Wide | Still after 1.8 s | Back to the resolver, then to the hall | Back to the resolver. Then .com gives the next clue. | 5, 6 |
| 27.2 | Travel | To the east island | Back to the resolver, then east | The last server holds the record. | 9 |
| 30.0 | Close-up | Still | The form is full | The address is 192.0.2.10. Keep it for one hour. | 9, 10 |
| 34.3 | Travel | To the resolver | The copy goes on the shelf. The arm closes. The dial fills | The resolver keeps a copy, and starts a timer. | 10, 11 |
| 38.2 | Wide | To the south-west | The answer goes home, then to the web server | The browser gets the address, and goes to the page. | 1 |
| 43.0 | Cutaway | Still | Chapter 3. Four blocks, one by one | First visit: four questions. One block is one question. | Count |
| 46.7 | Cutaway | Still | One block | Same hour, next visit: one. The shelf has the answer. | 11, count |
| 50.8 | Wide | To the east | Chapter 4. The record changes. The lights go to the new tower | Now the owner moves the page to a new address. | 12 |
| 55.0 | Close-up | Still after 2 s | The old copy is on the shelf | The resolver does not know. Its copy has time left. | 11, 12 |
| 59.1 | Close-up | Still | The dial goes to zero | Until the timer ends, you can get the old address. | 12 |
| 63.1 | Close-up | Still | The copy goes. The arm opens | At zero, the copy goes, and the road opens. | 13 |
| 66.8 | Wide | Back to the first frame | A new question goes east and comes back | The next question brings the new address. | 13 |
| 70.2 | Wide | Still | The new copy is on the shelf, and the timer starts again. Sources | Fast, because it remembers. Sometimes late, for the same reason. | 11, 12 |
