"""Website editor for melissamckennalcsw.com.

Run it (or double-click "Edit Website.bat"), then open http://localhost:5191
Click any text on a page, type, and press Save. The site rebuilds automatically.
Publish sends the saved changes live.

Only words change here. Layout, links and images stay as they are.
Every save keeps a backup copy in website/.edit_backups/.
"""
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent          # website/
SRC = ROOT / "src"
DIST = ROOT / "dist"
CONFIG = ROOT / "config.json"
BACKUPS = ROOT / ".edit_backups"
PORT = 5191

# Pages she can edit, in the order they show in the menu. Welcome slides are made by make_slides.py.
SKIP_PAGES = {"404.html", "thanks.html"}

PAGE_NAMES = {
    "index.html": "Home", "executives.html": "For leaders", "burnout.html": "Burnout", "trauma.html": "Trauma",
    "work-with-me.html": "How I work", "intensives.html": "Intensives", "fees.html": "Fees",
    "consulting.html": "For practices", "trainings.html": "Trainings", "mentorship.html": "Mentorship",
    "about.html": "About", "faq.html": "FAQ", "contact.html": "Contact", "privacy.html": "Privacy",
    "terms.html": "Terms",
}

SETTING_LABELS = {
    "RATE": "Individual session, 50 min ($)", "RATE_60": "Individual session, 60 min ($)",
    "COUPLES_RATE": "Couples session ($)", "HALF_DAY": "Intensive, half day ($)", "FULL_DAY": "Intensive, full day ($)",
    "TWO_DAY": "Intensive, two days ($)", "MENTOR_SESSION": "Mentorship, single session ($)",
    "MENTOR_3MO": "Mentorship, three months ($)", "MENTOR_GROUP": "Mentorship group, per month ($)",
    "MENTOR_LEAD_SESSION": "Leadership mentorship, single ($)", "MENTOR_LEAD_3MO": "Leadership mentorship, three months ($)",
    "CD_REVIEW": "Clinical review ($)", "CD_DIRECTOR": "Fractional clinical director, per month ($)",
    "CD_SUPERVISION": "Fractional clinical director with supervision, per month ($)",
    "CD_TRACK": "Clinician track, per clinician ($)", "CD_WORKSHOP": "Team training, half day ($)",
    "TRAIN_90": "Training, 90 minutes ($)", "TRAIN_FULL": "Training, full day ($)",
    "FOUNDATIONS_SEAT": "Clinical Foundations, per seat ($)", "FOUNDATIONS_TEAM": "Clinical Foundations, per team ($)",
    "SESSION_LENGTH": "Session length wording", "EMAIL": "Email shown on the site", "PHONE": "Phone shown on the site",
    "BOOKING_URL": "Booking link", "PSYCHOLOGY_TODAY_URL": "Psychology Today link", "LINKEDIN_URL": "LinkedIn link", "HEARTFULL_URL": "Heartfull Wisdom coaching site link",
}


# ---------- reuse the real build's settings logic, so the editor shows exactly what the site shows ----------
def load_build_env():
    """Run the top of build.py (settings and partials) without building."""
    code = (ROOT / "build.py").read_text(encoding="utf-8")
    code = code.split("if DIST.exists():")[0]
    ns = {"__file__": str(ROOT / "build.py"), "__name__": "build_env"}
    exec(compile(code, "build.py", "exec"), ns)
    return ns


def sha(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


# ---------- turn a source file into editable HTML ----------
CHUNK_SPLIT = re.compile(r"<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", re.S | re.I)
NO_EDIT_INSIDE = {"title", "textarea", "option", "select"}


def mark_editable(text, fileid, offset=0):
    """Wrap each run of visible words in a span that remembers where it came from."""
    out, pos, open_tag = [], 0, ""
    for m in CHUNK_SPLIT.finditer(text):
        out.append(wrap_text(text[pos:m.start()], pos + offset, fileid, open_tag))
        tag = m.group(0)
        out.append(tag)
        t = re.match(r"<\s*(/?)\s*([a-zA-Z0-9]+)", tag)
        if t:
            open_tag = "" if t.group(1) else t.group(2).lower()
        pos = m.end()
    out.append(wrap_text(text[pos:], pos + offset, fileid, open_tag))
    return "".join(out)


def wrap_text(chunk, start, fileid, open_tag):
    core = chunk.strip()
    if not core or "{{>" in core or open_tag in NO_EDIT_INSIDE:
        return chunk
    lead = len(chunk) - len(chunk.lstrip())
    s = start + lead
    e = s + len(core)
    before, after = chunk[:lead], chunk[lead + len(core):]
    if "{{" in core:   # contains a setting like a fee: change it on the Fees and settings page
        return f'{before}<span class="ed-ro" title="This comes from Fees and settings">{core}</span>{after}'
    return f'{before}<span class="ed" data-f="{fileid}" data-o="{s}" data-e="{e}">{core}</span>{after}'


def page_meta(raw):
    m = re.match(r"\s*<!--(.*?)-->", raw, re.S)
    meta = {}
    if m:
        for part in m.group(1).split("|"):
            if ":" in part:
                k, v = part.split(":", 1)
                meta[k.strip().lower()] = v.strip()
    return meta, (m.end() if m else 0)


def render_edit_page(name):
    env = load_build_env()
    f = SRC / name
    raw = f.read_text(encoding="utf-8")
    meta, body_start = page_meta(raw)
    files = {name: sha(raw)}

    body = mark_editable(raw[body_start:], name, body_start)

    def include(m):
        pname = m.group(1)
        p = SRC / "_partials" / f"{pname}.html"
        ptext = p.read_text(encoding="utf-8")
        fid = f"_partials/{pname}.html"
        files[fid] = sha(ptext)
        return mark_editable(ptext, fid, 0)

    body = re.sub(r"\{\{>\s*(\w+)\s*\}\}", include, body)

    vars_ = {"TITLE": meta.get("title", ""), "DESC": meta.get("desc", ""), "PATH": "", "NAV": meta.get("nav", "")}
    for n in ("work", "fees", "trainings", "intensives", "mentorship", "consulting", "executives", "about", "faq",
              "contact", "burnout", "trauma"):
        vars_[f"ON_{n.upper()}"] = ' aria-current="page"' if vars_["NAV"] == n else ""
    vars_["CANONICAL"] = env["cfg"]["DOMAIN"] + "/" + ("" if name == "index.html" else name)
    merged = {**env["cfg"], **vars_}
    body = re.sub(r"\{\{(\w+)\}\}", lambda m: str(merged.get(m.group(1), m.group(0))), body)

    body = re.sub(r"<head>", lambda m: '<head><base href="/site/">', body, count=1, flags=re.I)
    body = re.sub(r"<body([^>]*)>", lambda m: "<body" + m.group(1) + " class=\"editing\">" if "class=" not in m.group(1) else m.group(0).replace('class="', 'class="editing '), body, count=1, flags=re.I)
    toolbar = TOOLBAR.replace("__PAGE__", name).replace("__FILES__", json.dumps(files))
    toolbar = toolbar.replace("__TITLE__", html.escape(meta.get("title", ""))).replace(
        "__DESC__", html.escape(meta.get("desc", "")))
    toolbar = toolbar.replace("__OPTIONS__", page_options(name))
    return re.sub(r"</body>", lambda m: toolbar + "</body>", body, count=1, flags=re.I)


def editable_pages():
    pages = [p.name for p in sorted(SRC.glob("*.html")) if p.name not in SKIP_PAGES and not p.name.startswith("welcome")]
    order = list(PAGE_NAMES)
    return sorted(pages, key=lambda p: (order.index(p) if p in order else 99, p))


def label(p):
    if p in PAGE_NAMES:
        return PAGE_NAMES[p]
    if p.startswith("therapy-"):
        return "City page: " + p[8:-5].replace("-", " ").title()
    return p


def page_options(current):
    return "".join(
        f'<option value="{p}"{" selected" if p == current else ""}>{html.escape(label(p))}</option>' for p in editable_pages())


# ---------- saving ----------
def backup(path):
    BACKUPS.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    rel = path.relative_to(ROOT).as_posix().replace("/", "__")
    shutil.copy(path, BACKUPS / f"{stamp}__{rel}")


def apply_edits(payload):
    page = payload["page"]
    hashes = payload["files"]
    by_file = {}
    for ed in payload["edits"]:
        by_file.setdefault(ed["f"], []).append(ed)
    changed = []
    for fid, eds in by_file.items():
        if fid not in hashes:
            raise ValueError("Unknown file " + fid)
        path = (SRC / fid).resolve()
        if SRC.resolve() not in path.parents:
            raise ValueError("Bad file path")
        text = path.read_text(encoding="utf-8")
        if sha(text) != hashes[fid]:
            raise ValueError(f"{fid} changed since this page was opened. Reload the page and make the edit again.")
        for ed in sorted(eds, key=lambda d: d["o"], reverse=True):
            o, e = int(ed["o"]), int(ed["e"])
            old_core = text[o:e]
            new_plain = " ".join(ed["text"].split())
            new_core = html.escape(new_plain, quote=False)
            text = text[:o] + new_core + text[e:]
            text = sync_structured_data(text, html.unescape(old_core), new_plain)
        backup(path)
        path.write_text(text, encoding="utf-8")
        changed.append(fid)
    meta = payload.get("meta")
    if meta:
        path = SRC / page
        text = path.read_text(encoding="utf-8")
        m, start = page_meta(text)
        if start:
            parts = [f"title: {meta['title'].strip()}", f"desc: {meta['desc'].strip()}"]
            for k, v in m.items():
                if k not in ("title", "desc"):
                    parts.append(f"{k}: {v}")
            new_header = "<!--" + "|".join(parts) + "-->"
            lead = re.match(r"\s*<!--.*?-->", text, re.S)
            if text[:lead.end()].strip() != new_header:
                if page not in changed:
                    backup(path)
                text = new_header + text[lead.end():]
                path.write_text(text, encoding="utf-8")
                changed.append(page + " (title and description)")
    return changed


def sync_structured_data(text, old_plain, new_plain):
    """FAQ answers are also stored for Google in a hidden block. Keep that copy matching."""
    if not old_plain or old_plain == new_plain:
        return text
    old_j = json.dumps(old_plain, ensure_ascii=False)[1:-1]
    new_j = json.dumps(new_plain, ensure_ascii=False)[1:-1]

    def fix(m):
        return m.group(0).replace(old_j, new_j)

    return re.sub(r'<script type="application/ld\+json">.*?</script>', fix, text, flags=re.S)


def rebuild():
    r = subprocess.run([sys.executable, str(ROOT / "build.py")], cwd=ROOT, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def pending_changes():
    code, out = git("status", "--short")
    return [l for l in out.splitlines() if l.strip()] if code == 0 else []


def publish():
    ok, out = rebuild()
    if not ok:
        return False, "The site didn't build, so nothing was published:\n" + out
    git("add", "-A")
    code, out = git("commit", "-m", "Website edits " + time.strftime("%Y-%m-%d %H:%M"))
    if code != 0 and "nothing to commit" in out:
        return True, "There was nothing new to publish."
    code, out2 = git("push")
    if code != 0:
        return False, "Saved on this computer, but sending it live failed. Ask Claude to look at this:\n" + out2
    return True, "Published. The live site updates in a minute or two."


# ---------- settings page ----------
def settings_page(msg=""):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    rows = []
    for k, v in cfg.items():
        if k.startswith("_") or k not in SETTING_LABELS:
            continue
        rows.append(f'<label><span>{html.escape(SETTING_LABELS[k])}</span>'
                    f'<input name="{k}" value="{html.escape(str(v))}"></label>')
    return SETTINGS_HTML.replace("__ROWS__", "".join(rows)).replace("__MSG__", msg).replace(
        "__OPTIONS__", page_options(""))


# ---------- web server ----------
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype="text/html; charset=utf-8", code=200):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index"):
            self.send_response(302)
            self.send_header("Location", "/page/index.html")
            self.end_headers()
            return
        if path == "/settings":
            return self.send(settings_page())
        if path.startswith("/page/"):
            name = path[6:]
            if name not in editable_pages():
                return self.send("No such page", code=404)
            try:
                return self.send(render_edit_page(name))
            except Exception as ex:  # show the problem instead of a blank page
                return self.send(f"<pre>Couldn't open this page for editing:\n{html.escape(repr(ex))}</pre>", code=500)
        if path.startswith("/preview/"):
            return self.static(DIST, path[9:] or "index.html")
        if path.startswith("/site/"):
            rel = path[6:]
            if rel.endswith(".html"):   # a link inside the page: open that page in the editor
                self.send_response(302)
                self.send_header("Location", "/page/" + rel)
                self.end_headers()
                return
            return self.static(SRC, rel)
        if path == "/api/status":
            return self.send(json.dumps({"pending": len(pending_changes())}), "application/json")
        self.send("Not found", code=404)

    def static(self, base, rel):
        p = (base / rel).resolve()
        if base.resolve() not in p.parents or not p.is_file():
            return self.send("Not found", code=404)
        types = {".css": "text/css", ".js": "application/javascript", ".svg": "image/svg+xml", ".png": "image/png",
                 ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".html": "text/html; charset=utf-8",
                 ".json": "application/json", ".ico": "image/x-icon", ".woff2": "font/woff2"}
        self.send(p.read_bytes(), types.get(p.suffix.lower(), "application/octet-stream"))

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        try:
            if path == "/api/save":
                changed = apply_edits(json.loads(body))
                ok, out = rebuild()
                msg = "Saved." if ok else "Saved, but the site didn't rebuild:\n" + out
                return self.send(json.dumps({"ok": ok, "msg": msg, "changed": changed}), "application/json")
            if path == "/api/settings":
                new = json.loads(body)
                cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
                for k, v in new.items():
                    if k in cfg and k in SETTING_LABELS:
                        cfg[k] = v.strip()
                backup(CONFIG)
                CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                ok, out = rebuild()
                return self.send(json.dumps({"ok": ok, "msg": "Saved." if ok else out}), "application/json")
            if path == "/api/publish":
                ok, msg = publish()
                return self.send(json.dumps({"ok": ok, "msg": msg}), "application/json")
        except Exception as ex:
            return self.send(json.dumps({"ok": False, "msg": str(ex)}), "application/json", 400)
        self.send("Not found", code=404)


TOOLBAR = r"""
<style>
  .ed { outline: 1px dashed transparent; border-radius: 2px; cursor: text; transition: outline-color .15s, background .15s; }
  .ed:hover { outline-color: #c9a76a; }
  .ed:focus { outline: 2px solid #c9a76a; background: rgba(201,167,106,.12); }
  .ed.changed { background: rgba(201,167,106,.25); }
  .ed-ro { outline: 1px dotted #9a9a9a; cursor: help; }
  #edbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 99999; background: #16231f; color: #f5f0e8;
    font: 500 14px/1.3 "Hanken Grotesk", system-ui, sans-serif; padding: 10px 16px; display: flex; gap: 10px;
    align-items: center; flex-wrap: wrap; box-shadow: 0 -4px 18px rgba(0,0,0,.25); }
  #edbar select, #edbar button, #edbar a { font: inherit; border-radius: 4px; }
  #edbar select { padding: 6px 8px; max-width: 220px; }
  #edbar button, #edbar a.b { background: #f5f0e8; color: #16231f; border: 0; padding: 7px 14px; cursor: pointer; text-decoration: none; }
  #edbar button.primary { background: #c9a76a; }
  #edbar button:disabled { opacity: .45; cursor: default; }
  #edbar .msg { flex: 1; min-width: 180px; color: #d9cfbd; white-space: pre-wrap; }
  #edmeta { display: none; position: fixed; left: 16px; right: 16px; bottom: 64px; z-index: 99999; background: #fff;
    color: #16231f; padding: 14px; border: 1px solid #d6cab6; box-shadow: 0 6px 24px rgba(0,0,0,.2); font: 14px system-ui, sans-serif; }
  #edmeta label { display: block; margin: 0 0 10px; font-weight: 600; }
  #edmeta input, #edmeta textarea { display: block; width: 100%; box-sizing: border-box; margin-top: 4px; font: 14px system-ui; padding: 6px; }
  #edmeta small { color: #666; font-weight: 400; }
  body { padding-bottom: 70px !important; }
</style>
<div id="edmeta">
  <label>Title in Google and the browser tab <small id="tcount"></small><input id="mtitle" value="__TITLE__"></label>
  <label>Description in Google results <small id="dcount"></small><textarea id="mdesc" rows="3">__DESC__</textarea></label>
  <small>Google shows about 60 characters of a title and about 155 of a description.</small>
</div>
<div id="edbar">
  <select id="edpage" title="Choose a page to edit">__OPTIONS__</select>
  <a class="b" href="/settings">Fees and settings</a>
  <button id="edmetabtn" type="button">Google title</button>
  <span class="msg" id="edmsg">Click any words to change them. Dotted words (like fees) change under Fees and settings.</span>
  <button id="edundo" type="button" disabled>Undo all</button>
  <button id="edsave" class="primary" type="button" disabled>Save</button>
  <a class="b" id="edprev" href="/preview/__PAGE__" target="_blank">Preview</a>
  <button id="edpub" type="button">Publish</button>
</div>
<script>
(() => {
  const PAGE = "__PAGE__";
  const FILES = __FILES__;
  const spans = [...document.querySelectorAll(".ed")];
  const orig = new Map();
  const norm = s => s.replace(/\s+/g, " ").trim();
  const msg = t => (document.getElementById("edmsg").textContent = t);
  const save = document.getElementById("edsave"), undo = document.getElementById("edundo");
  const mtitle = document.getElementById("mtitle"), mdesc = document.getElementById("mdesc");
  const metaOrig = [mtitle.value, mdesc.value];

  document.querySelectorAll("details").forEach(d => (d.open = true));
  spans.forEach(s => {
    orig.set(s, s.textContent);
    s.contentEditable = "true";
    s.spellcheck = true;
    s.addEventListener("input", refresh);
    s.addEventListener("keydown", e => {
      if (e.key === "Enter") { e.preventDefault(); }
      if (e.key === " " && (s.closest("summary") || s.closest("button"))) { e.preventDefault(); document.execCommand("insertText", false, " "); }
    });
    s.addEventListener("paste", e => {
      e.preventDefault();
      document.execCommand("insertText", false, (e.clipboardData.getData("text/plain") || "").replace(/\s+/g, " "));
    });
  });
  // Clicking a link inside the page shouldn't leave the page while editing.
  document.addEventListener("click", e => {
    const a = e.target.closest("a");
    if (a && !a.closest("#edbar")) e.preventDefault();
    const bt = e.target.closest("button");
    if (bt && !bt.closest("#edbar")) e.preventDefault();
    const sm = e.target.closest("summary");
    if (sm && e.target.closest(".ed")) e.preventDefault();
  }, true);
  document.querySelectorAll("form").forEach(f => f.addEventListener("submit", e => e.preventDefault()));

  function changed() { return spans.filter(s => norm(s.textContent) !== norm(orig.get(s))); }
  function metaChanged() { return mtitle.value !== metaOrig[0] || mdesc.value !== metaOrig[1]; }
  function refresh() {
    spans.forEach(s => s.classList.toggle("changed", norm(s.textContent) !== norm(orig.get(s))));
    const n = changed().length + (metaChanged() ? 1 : 0);
    save.disabled = undo.disabled = n === 0;
    if (n) msg(n + (n === 1 ? " change" : " changes") + " not saved yet.");
    counts();
  }
  function counts() {
    document.getElementById("tcount").textContent = "(" + mtitle.value.length + " characters)";
    document.getElementById("dcount").textContent = "(" + mdesc.value.length + " characters)";
  }
  mtitle.addEventListener("input", refresh); mdesc.addEventListener("input", refresh); counts();
  document.getElementById("edmetabtn").onclick = () => {
    const box = document.getElementById("edmeta");
    box.style.display = box.style.display === "block" ? "none" : "block";
  };
  undo.onclick = () => {
    spans.forEach(s => (s.textContent = orig.get(s)));
    mtitle.value = metaOrig[0]; mdesc.value = metaOrig[1];
    refresh(); msg("Changes undone.");
  };
  save.onclick = async () => {
    const edits = changed().map(s => ({ f: s.dataset.f, o: +s.dataset.o, e: +s.dataset.e, text: s.textContent }));
    for (const s of changed()) {
      if (!norm(s.textContent)) { msg("One of the changed spots is empty. Put words back or press Undo all."); s.focus(); return; }
    }
    save.disabled = true; msg("Saving...");
    const body = { page: PAGE, files: FILES, edits, meta: metaChanged() ? { title: mtitle.value, desc: mdesc.value } : null };
    const r = await fetch("/api/save", { method: "POST", body: JSON.stringify(body) }).then(r => r.json()).catch(e => ({ ok: false, msg: String(e) }));
    if (r.ok) { location.reload(); sessionStorage.setItem("edmsg", "Saved. Press Publish when you want it live."); }
    else { msg(r.msg); save.disabled = false; }
  };
  document.getElementById("edpage").onchange = e => {
    if (changed().length || metaChanged()) { if (!confirm("You have changes that aren't saved. Leave this page anyway?")) { e.target.value = PAGE; return; } }
    location.href = "/page/" + e.target.value;
  };
  document.getElementById("edpub").onclick = async () => {
    if (changed().length || metaChanged()) { msg("Save first, then publish."); return; }
    if (!confirm("Send all saved changes to the live website now?")) return;
    msg("Publishing...");
    const r = await fetch("/api/publish", { method: "POST", body: "{}" }).then(r => r.json()).catch(e => ({ ok: false, msg: String(e) }));
    msg(r.msg);
  };
  window.addEventListener("beforeunload", e => { if (changed().length || metaChanged()) { e.preventDefault(); e.returnValue = ""; } });
  const flash = sessionStorage.getItem("edmsg"); if (flash) { msg(flash); sessionStorage.removeItem("edmsg"); }
})();
</script>
"""

SETTINGS_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><title>Fees and settings</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
 body { font: 15px/1.5 "Hanken Grotesk", system-ui, sans-serif; background: #f5f0e8; color: #16231f; margin: 0; padding: 24px; }
 .wrap { max-width: 720px; margin: 0 auto; }
 h1 { font: 400 28px Georgia, serif; margin: 0 0 4px; }
 p { color: #5d625c; margin: 0 0 18px; }
 label { display: grid; grid-template-columns: 1fr 220px; gap: 12px; align-items: center; padding: 8px 0; border-bottom: 1px solid #d6cab6; }
 input { font: inherit; padding: 6px 8px; border: 1px solid #c8bca8; border-radius: 4px; }
 .bar { position: sticky; bottom: 0; background: #16231f; color: #f5f0e8; padding: 10px 14px; margin-top: 18px; display: flex; gap: 10px; align-items: center; border-radius: 6px; }
 .bar button, .bar a, .bar select { font: inherit; border: 0; border-radius: 4px; padding: 7px 14px; cursor: pointer; text-decoration: none; }
 .bar button { background: #c9a76a; color: #16231f; }
 .bar a { background: #f5f0e8; color: #16231f; }
 #msg { flex: 1; }
 @media (max-width: 600px) { label { grid-template-columns: 1fr; gap: 4px; } }
</style></head><body><div class="wrap">
<h1>Fees and settings</h1>
<p>Type numbers without the $ sign, with commas if you like (for example 1,250). Saving updates every page that shows that fee.</p>
<form id="f">__ROWS__</form>
<div class="bar"><select onchange="location.href='/page/'+this.value"><option value="">Edit a page...</option>__OPTIONS__</select>
<span id="msg">__MSG__</span><button type="button" id="s">Save</button></div>
</div>
<script>
document.getElementById("s").onclick = async () => {
  const data = Object.fromEntries(new FormData(document.getElementById("f")));
  document.getElementById("msg").textContent = "Saving...";
  const r = await fetch("/api/settings", { method: "POST", body: JSON.stringify(data) }).then(r => r.json());
  document.getElementById("msg").textContent = r.ok ? "Saved. Press Publish on any page when you want it live." : r.msg;
};
</script></body></html>"""


def main():
    url = f"http://localhost:{PORT}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("The editor is already running. Opening it in your browser.")
        webbrowser.open(url)
        return
    print("Website editor is running at " + url)
    print("Leave this window open while you edit. Close it when you're done.")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
