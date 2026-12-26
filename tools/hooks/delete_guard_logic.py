"""The logic of delete_guard.py. See that file for the rule, the allowlist and what stays open."""
import json
import os
import re
import shlex
import sys
import tempfile

ALLOW_PREFIX = "kit-copy-"
DELETERS = {"rm", "rmdir", "unlink", "shred", "srm", "trash"}
WRAPPERS = {"sudo", "env", "command", "builtin", "nohup", "nice", "time", "exec", "doas"}
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")", "\n", ";;", "|&"}
SCRIPT_DELETE = re.compile(r"shutil\.rmtree|os\.(remove|unlink|rmdir|removedirs)\b|\.unlink\(|\.rmdir\(|"
                           r"\.(rm|rmSync|unlinkSync|rmdirSync|rmtree)\s*\(|rimraf|File\.delete|FileUtils\.rm")
INTERPRETER = re.compile(r"\b(python[0-9.]*|node|ruby|perl|deno|bun|osascript|php)\b")
WHERE = ("Deletes are allowed only inside a folder named %s* in the system temp folder. "
         "Make each copy with: mktemp -d -t %sXXXXXX (or Python tempfile.mkdtemp(prefix=\"%s\")). "
         "Anything else: leave it, and tell the lead or the person." % (ALLOW_PREFIX, ALLOW_PREFIX, ALLOW_PREFIX))


def temp_roots():
    roots = {"/tmp", "/private/tmp", "/var/tmp", "/private/var/tmp", tempfile.gettempdir(), os.environ.get("TMPDIR", "")}
    return {os.path.realpath(r) for r in roots if r}


def allowed(path, cwd):
    """True when the path lies in (or is) a kit-copy-* folder inside a temp folder."""
    full = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
    roots = temp_roots()
    parts = full.split(os.sep)
    for i in range(len(parts), 0, -1):
        if parts[i - 1].startswith(ALLOW_PREFIX):
            parent = os.sep.join(parts[:i - 1]) or os.sep
            if any(parent == r or parent.startswith(r + os.sep) for r in roots):
                return True
    return False


def fixed_part(arg):
    """The part of a path before its first glob character; None when it holds a variable or a substitution."""
    if "$" in arg or "`" in arg:
        return None
    m = re.search(r"[*?\[{]", arg)
    return arg if not m else (os.path.dirname(arg[:m.start()]) or ".")


def split_commands(text):
    lex = shlex.shlex(text, posix=True, punctuation_chars=";&|()")
    lex.whitespace_split = True
    lex.commenters = ""
    cmds, cur = [], []
    for tok in lex:
        if tok in SEPARATORS or set(tok) <= set(";&|()"):
            if cur:
                cmds.append(cur)
            cur = []
        else:
            cur.append(tok)
    if cur:
        cmds.append(cur)
    return cmds


def strip_wrappers(words):
    while words and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]) or os.path.basename(words[0]) in WRAPPERS):
        w = os.path.basename(words[0])
        words = words[1:]
        if w == "sudo":
            while words and words[0].startswith("-"):
                words = words[1:]
    return words


def operands(args):
    out, opts_done = [], False
    for a in args:
        if not opts_done and a == "--":
            opts_done = True
        elif not opts_done and a.startswith("-") and a != "-":
            continue
        else:
            out.append(a)
    return out


def targets(words):
    """The paths a simple command deletes: None if it deletes nothing, ['?'] if they cannot be seen."""
    words = strip_wrappers(words)
    if not words:
        return None
    name = os.path.basename(words[0])
    args = words[1:]
    if name == "xargs":
        rest = [a for a in args if not a.startswith("-")]
        return ["?"] if rest and os.path.basename(rest[0]) in DELETERS else None
    if name in DELETERS:
        return operands(args) or ["?"]
    if name == "find":
        execs = [i for i, a in enumerate(args) if a in ("-exec", "-execdir", "-ok", "-okdir")]
        deletes = "-delete" in args or any(i + 1 < len(args) and os.path.basename(args[i + 1]) in DELETERS for i in execs)
        if not deletes:
            return None
        starts = []
        for a in args:
            if a.startswith("-") or a in ("(", "!"):
                break
            starts.append(a)
        return starts or ["."]
    if name == "git" and args:
        sub = [a for a in args if not a.startswith("-")]
        if sub and sub[0] in ("clean", "rm"):
            paths = operands(args[args.index(sub[0]) + 1:])
            return paths or (["."] if sub[0] == "clean" else ["?"])
    return None


def check(command, cwd):
    """Return None to allow, or the reason to refuse."""
    if SCRIPT_DELETE.search(command) and INTERPRETER.search(command):
        return "this command deletes from inside a script, so the guard cannot see what it deletes"
    try:
        cmds = split_commands(command)
    except ValueError:
        if re.search(r"\b(rm|rmdir|unlink|shred)\b|-delete\b|git\s+(clean|rm)\b", command):
            return "the guard cannot read this command, and it may delete"
        return None
    here = cwd
    for words in cmds:
        bare = strip_wrappers(words)
        if bare and bare[0] == "cd":
            dest = bare[1] if len(bare) > 1 else os.path.expanduser("~")
            here = os.path.join(here, os.path.expanduser(dest)) if fixed_part(dest) == dest else None
            continue
        paths = targets(words)
        if paths is None:
            continue
        for p in paths:
            fixed = fixed_part(p) if p != "?" else None
            if fixed is None or here is None:
                return "it deletes a target the guard cannot see (%s)" % (p if p != "?" else "no plain path")
            if not allowed(fixed, here):
                return "it deletes %s, which is outside a %s* temp folder" % (p, ALLOW_PREFIX)
    return None


def run(stdin_text):
    data = json.loads(stdin_text or "{}")
    if data.get("tool_name") != "Bash":
        return 0
    command = (data.get("tool_input") or {}).get("command") or ""
    cwd = data.get("cwd") or os.getcwd()
    reason = check(command, cwd)
    if reason is None:
        return 0
    print("delete_guard: refused: %s. %s" % (reason, WHERE), file=sys.stderr)
    return 2
