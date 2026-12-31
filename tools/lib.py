"""Read a HyperFrames project and write normal <audio> elements into it.

The page stays the source of truth. `sync` never replaces an element that a
person changed, unless `force` is set.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = "douga.audio.json"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
AUDIO = re.compile(r"<audio\b[^>]*>\s*</audio>")
FIELDS = (("src", "src"), ("start", "data-start"), ("duration", "data-duration"), ("media_start", "data-media-start"),
          ("volume", "data-volume"), ("track", "data-track-index"), ("kind", "data-douga"))


def num(value):
    return f"{round(float(value), 3):g}"


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout
    return float(out.strip())


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def voice_env(env, root=ROOT):
    """Give HyperFrames the Python of `.venv-voice` (made by scripts/setup_voice.py), if the person did not choose one."""
    python = Path(root) / ".venv-voice" / "bin" / "python"
    return dict(env, HYPERFRAMES_PYTHON=str(python)) if python.exists() and not env.get("HYPERFRAMES_PYTHON") else dict(env)


def hyperframes(*args, cwd=None):
    """Run the pinned HyperFrames CLI of this repository."""
    cli = ROOT / "node_modules" / ".bin" / "hyperframes"
    if not cli.exists():
        raise SystemExit("HyperFrames is not installed. Run `npm ci` in the repository root.")
    if not shutil.which("node"):
        raise SystemExit("`node` is not on PATH. Run the command through mise (`mise exec -- python3 ...`) or put Node 24 on PATH.")
    env = dict(voice_env(os.environ), HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1")
    return subprocess.run([str(cli), *map(str, args)], capture_output=True, text=True, cwd=cwd, env=env)


class _Scenes(HTMLParser):
    """Collect the timed clips of the page that are not sound, and their text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.clips, self.open, self.root = [], [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-composition-id" in a and self.root is None:
            self.root = a
        if tag in VOID:
            return
        clip = None
        if "data-start" in a and "data-duration" in a and a.get("id") and tag not in ("audio", "video") and "data-composition-id" not in a:
            clip = dict(id=a["id"], start=float(a["data-start"]), duration=float(a["data-duration"]), nodes=[], heads=[])
            self.clips.append(clip)
        self.stack.append((tag, clip))
        if clip:
            self.open.append(clip)

    def handle_endtag(self, tag):
        while self.stack:
            name, clip = self.stack.pop()
            if clip:
                self.open.remove(clip)
            if name == tag:
                break

    def handle_data(self, data):
        if not self.open or any(t in ("script", "style") for t, _ in self.stack):
            return
        if not data.strip() and data not in (" ", "\xa0"):
            return
        head = any(t in ("h1", "h2", "h3") for t, _ in self.stack)
        for clip in self.open:
            clip["nodes"].append(data)
            if head:
                clip["heads"].append(data)


def join(nodes):
    """Join text nodes. Nodes of one character are letters of one typed line."""
    out, last = "", ""
    for node in nodes:
        letter = len(node) == 1 and len(last) == 1
        out += node if letter or not out else " " + node.strip()
        last = node
    return re.sub(r"\s+", " ", out.replace("\xa0", " ")).strip()


class Film:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.page = self.dir / "index.html"
        self.html = self.page.read_text()
        parser = _Scenes()
        parser.feed(self.html)
        if parser.root is None:
            raise SystemExit(f"{self.page}: no element with data-composition-id")
        self.duration = float(parser.root.get("data-duration", 0))
        self.scenes = []
        for clip in sorted(parser.clips, key=lambda c: c["start"]):
            if clip["start"] == 0 and clip["duration"] >= self.duration and len(parser.clips) > 1:
                continue                                    # a layer for the full film, not a scene
            text = join(clip["nodes"])
            self.scenes.append(dict(id=clip["id"], start=clip["start"], duration=clip["duration"], text=text,
                                    headline=join(clip["heads"]) or " ".join(text.split()[:12])))

    # ---- sound elements -------------------------------------------------
    @staticmethod
    def _read(tag):
        get = lambda name: (re.search(rf'\s{name}="([^"]*)"', tag) or [None, None])[1]
        item = {}
        for key, name in FIELDS:
            value = get(name)
            if value is not None:
                item[key] = value if key in ("src", "kind") else float(value)
        return get("id"), item

    def audio(self):
        return {i: dict(item, tag=m.group(0)) for m in AUDIO.finditer(self.html) for i, item in [self._read(m.group(0))] if i}

    @staticmethod
    def _tag(ident, want, old=None):
        if old is None:
            old = f'<audio id="{ident}" class="clip"></audio>'
        for key, name in FIELDS:
            if key not in want:
                continue
            value = want[key] if key in ("src", "kind") else num(want[key])
            if re.search(rf'\s{name}="', old):
                old = re.sub(rf'(\s{name}=")[^"]*"', lambda m: m.group(1) + str(value) + '"', old, count=1)
            else:
                old = old.replace("></audio>", f' {name}="{value}"></audio>', 1)
        return old

    @staticmethod
    def _same(a, b):
        keys = [k for k, _ in FIELDS if k in a or k in b]
        return all(num(a.get(k, 0)) == num(b.get(k, 0)) if k not in ("src", "kind") else a.get(k) == b.get(k) for k in keys)

    def _put(self, ident, tag):
        now = self.audio().get(ident)
        if now:
            self.html = self.html.replace(now["tag"], tag, 1)
        else:
            root = re.search(r"<[a-z]+\b[^>]*data-composition-id[^>]*>", self.html)
            self.html = self.html[:root.end()] + "\n" + tag + self.html[root.end():]

    def sync(self, want, force=False):
        """Write the elements in `want`. Return what was done for each id."""
        path = self.dir / STATE
        state = json.loads(path.read_text()) if path.exists() else {}
        result, page = {}, self.audio()
        for ident, item in want.items():
            item = {k: v for k, v in item.items() if k in dict(FIELDS)}
            now, entry = page.get(ident), state.get(ident)
            if force or (now is None and not (entry and entry["manual"])):
                tag = self._tag(ident, item, now and now["tag"])
                result[ident] = "updated" if now else "added"
                self._put(ident, tag)
                state[ident] = dict(manual=False, tag=tag)
            elif now is None:
                self._put(ident, entry["tag"])
                result[ident] = "manual edit restored"
            elif entry is None or entry["manual"] or now["tag"] != entry["tag"] and not self._same(now, self._read(entry["tag"])[1]):
                state[ident] = dict(manual=True, tag=now["tag"])
                result[ident] = "manual edit kept"
            elif self._same(now, item):
                state[ident] = dict(manual=False, tag=now["tag"])       # keeps attributes that other tools added
                result[ident] = "same"
            else:
                tag = self._tag(ident, item, now["tag"])
                self._put(ident, tag)
                state[ident] = dict(manual=False, tag=tag)
                result[ident] = "updated"
        self.page.write_text(self.html)
        path.write_text(json.dumps(state, indent=1) + "\n")
        return result


def table(rows, columns):
    """Print a plain text table."""
    cells = [[str(r.get(c, "")) for c in columns] for r in rows]
    width = [max(len(c), *(len(row[i]) for row in cells)) if cells else len(c) for i, c in enumerate(columns)]
    for row in [list(columns), ["-" * w for w in width], *cells]:
        print("  ".join(v.ljust(w) for v, w in zip(row, width)).rstrip())


def copy_in(source, folder):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / Path(source).name
    if Path(source).resolve() != target.resolve():
        shutil.copy(source, target)
    return target
