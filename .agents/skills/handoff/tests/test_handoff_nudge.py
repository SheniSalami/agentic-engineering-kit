"""Tests for the handoff reminder. Each one runs the real script with a real hook payload.

python3 -m pytest -q tests/test_handoff_nudge.py
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

import pytest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "handoff_nudge.py")
SID = "abcd1234-0000-0000-0000-000000000000"


class World:
    def __init__(self, tmp):
        self.repo = tmp / "myrepo"
        self.repo.mkdir()
        self.home = tmp / "notes"
        self.cfg = tmp / "cfg"
        (self.cfg / "sessions").mkdir(parents=True)
        self.log = tmp / "log.jsonl"
        self.log.write_text("")
        self.git("init", "-q", "-b", "work")
        old = "2020-01-01T00:00:00"
        env = dict(os.environ, GIT_COMMITTER_DATE=old, GIT_AUTHOR_DATE=old)
        cmd = ["git", "-c", "user.name=t", "-c", "user.email=t", "commit", "-q", "--allow-empty", "-m", "x"]
        subprocess.run(cmd, cwd=str(self.repo), env=env, check=True)
        self.entry(120, "user")

    def git(self, *a):
        subprocess.run(["git"] + list(a), cwd=str(self.repo), check=True)

    def entry(self, minutes_ago, tool, **inp):
        t = datetime.fromtimestamp(time.time() - minutes_ago * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        content = "hello" if tool == "user" else [{"type": "tool_use", "name": tool, "input": inp}]
        with open(str(self.log), "a") as f:
            f.write(json.dumps({"timestamp": t, "message": {"content": content}}) + "\n")

    def note(self, path, minutes_ago):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("note")
        t = time.time() - minutes_ago * 60
        os.utime(str(path), (t, t))

    def title(self, name):
        (self.cfg / "sessions" / "1.json").write_text(json.dumps({"sessionId": SID, "name": name}))

    def env(self, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "AGENT_", "HANDOFF_"))}
        env.update(CLAUDE_CODE_ENTRYPOINT="cli", CLAUDE_CODE_SESSION_ATTENDED="1", HANDOFF_HOME=str(self.home))
        env.update(CLAUDE_CONFIG_DIR=str(self.cfg), CLAUDE_CODE_SESSION_ID=SID)
        env.update(extra)
        return env

    def stop(self, *args, **extra):
        active = extra.pop("active", False)
        payload = {
            "session_id": SID,
            "cwd": str(self.repo),
            "transcript_path": str(self.log),
            "stop_hook_active": active,
        }
        r = subprocess.run(
            [sys.executable, SCRIPT] + list(args),
            input=json.dumps(payload),
            env=self.env(**extra),
            capture_output=True,
            text=True,
        )
        assert r.returncode == 0 and not r.stderr, r.stderr
        return json.loads(r.stdout) if r.stdout else {}

    def where(self, **extra):
        r = subprocess.run(
            [sys.executable, SCRIPT, "--where"],
            cwd=str(self.repo),
            env=self.env(**extra),
            capture_output=True,
            text=True,
        )
        return r.stdout


@pytest.fixture
def w(tmp_path):
    return World(tmp_path)


def test_a_asks_when_work_changed_and_note_is_old(w):
    w.note(w.home / "myrepo" / "work-abcd1234.md", 60)
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    out = w.stop()
    assert out["decision"] == "block" and "work-abcd1234.md" in out["reason"]


def test_b_next_turn_end_does_not_ask_again(w):
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    assert w.stop()["decision"] == "block"
    assert w.stop() == {}


def test_c_headless_run_does_nothing(w):
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    assert w.stop(CLAUDE_CODE_ENTRYPOINT="sdk-cli", CLAUDE_CODE_SESSION_ATTENDED="0") == {}
    assert w.stop(CLAUDE_CODE_SESSION_ATTENDED="0") == {}
    assert w.stop()["decision"] == "block"  # the same case with a person there does ask


def test_never_loops(w):
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    assert w.stop(active=True) == {}


def test_fresh_note_is_silent(w):
    w.note(w.home / "myrepo" / "work-abcd1234.md", 20)
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    assert w.stop() == {}


def test_reading_only_is_silent_even_with_old_unsaved_files(w):
    w.note(w.repo / "old.txt", 600)  # an unsaved file from long ago
    w.entry(10, "Bash", command="ls")
    assert w.stop() == {}
    w.note(w.repo / "new.txt", 5)  # a file written through the shell just now
    assert w.stop()["decision"] == "block"


def test_other_windows_change_is_not_this_windows(w):
    w.note(w.repo / "new.txt", 5)
    assert w.stop() == {}


def test_writing_only_the_note_is_silent(w):
    note = w.home / "myrepo" / "work-abcd1234.md"
    w.note(note, 60)
    w.entry(10, "Edit", file_path=str(note))
    assert w.stop() == {}


def test_team_member_and_lead_find_their_own_note(w):
    w.note(w.repo / ".team" / "handoffs" / "Nova.md", 60)
    (w.repo / ".team" / "TEAM.md").write_text("- Lead: Boss (the first tab)\n")
    t = w.repo / ".agents" / "skills" / "agent-team" / "templates" / "handoff.md"
    w.note(t, 600)
    t.write_text("<!-- 60 lines at most. -->")
    assert ".team/handoffs/Nova.md" in w.where(AGENT_ROLE="Nova")
    assert "60 lines at most" in w.where(AGENT_ROLE="Nova")
    w.title("Nova (wave 1)")
    assert ".team/handoffs/Nova.md" in w.where()
    w.title("Checkout (Lead)")
    assert ".team/handoffs/Boss.md" in w.where()
    (w.repo / ".team" / "TEAM.md").write_text("- Lead: the first tab in this workspace\n")
    assert ".team/handoffs/Lead.md" in w.where()  # no name given: "Lead", never the word "the"
    w.title("Some other chat")
    assert "myrepo/work-abcd1234.md" in w.where()


def test_roster_and_pointer(w):
    (w.repo / "agent-team" / "teams").mkdir(parents=True)
    (w.repo / "agent-team" / "teams" / "t.json").write_text(
        json.dumps({"home": str(w.home / "team"), "roles": {"Boss": {"session_name": "Boss (Shop)"}}})
    )
    assert "team/handoffs/frank.md" in w.where(AGENT_TEAM="t", AGENT_ROLE="Frank")
    w.title("Boss (Shop)")
    assert "team/handoffs/boss.md" in w.where()
    w.home.mkdir(exist_ok=True)
    (w.home / "config.json").write_text(json.dumps({"notes": {str(w.repo): "/elsewhere/HANDOFF.md"}}))
    assert "/elsewhere/HANDOFF.md" in w.where()


def test_whole_computer_copy_acts_only_where_it_should(w):
    w.entry(10, "Edit", file_path=str(w.repo / "a.py"))
    assert w.stop("--outside") == {}  # repo not listed
    w.home.mkdir(exist_ok=True)
    (w.home / "config.json").write_text(json.dumps({"repos": ["myrepo"]}))
    s = w.repo / ".claude" / "settings.json"
    s.parent.mkdir()
    s.write_text("run handoff_nudge.py")
    assert w.stop("--outside") == {}  # the project starts it itself
    s.write_text("run checkpoint_nudge.py")
    assert w.stop("--outside", AGENT_TEAM="t", AGENT_ROLE="Frank") == {}  # the older team reminder
    assert w.stop("--outside")["decision"] == "block"


def test_broken_input_is_silent(w):
    r = subprocess.run([sys.executable, SCRIPT], input="not json", env=w.env(), capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout == ""
