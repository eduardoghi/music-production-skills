"""How the render process watcher treats dialogs, with a fake process, fake windows and a fake clock."""

import types
from pathlib import Path

from mps import render

SCAN = {"title": "Scanning VST plugins...", "labels": [], "buttons": ["Cancel"]}
ERROR = {"title": "Missing plugins", "labels": ["Could not load Foo.vst3"], "buttons": ["OK"]}
# the delay countdown as it was once listed, before its title was set
UNTITLED_COUNTDOWN = {"title": "", "labels": ["Render will begin in:"], "buttons": ["Render now", "Cancel"]}
UNTITLED_ERROR = {"title": "", "labels": ["Could not load Foo.vst3"], "buttons": ["OK"]}
UNTITLED_COUNTDOWN_TEXT_OTHER_BUTTONS = {"title": "", "labels": ["Render will begin in:"], "buttons": ["OK"]}


class FakeProcess:
    def __init__(self, polls):
        self.polls = polls  # how many polls report the process as running
        self.pid = 1234
        self.returncode = None
        self.killed = False

    def poll(self):
        if self.killed or self.polls <= 0:
            self.returncode = 0 if not self.killed else -9
            return self.returncode
        self.polls -= 1
        return None

    def kill(self):
        self.killed = True


def run(monkeypatch, polls, dialogs, step=1.0, **kw):
    proc = FakeProcess(polls)
    clock = {"t": 0.0}

    def fake_time():
        clock["t"] += step
        return clock["t"]

    monkeypatch.setattr(render.subprocess, "Popen", lambda cmd, env: proc)
    monkeypatch.setattr(render.time, "time", fake_time)
    monkeypatch.setattr(render.time, "sleep", lambda s: None)
    windows = types.SimpleNamespace(dialogs=lambda pid=None: dialogs)
    result = render._run(
        ["reaper.exe"], {}, Path("unused.json"), "renderproject", kw.pop("timeout", 600.0), 0.0, windows, **kw
    )
    return result, proc


def test_the_plugin_scan_window_is_progress(monkeypatch):
    result, proc = run(monkeypatch, polls=5, dialogs=[SCAN])
    assert result["ok"] is True
    assert not proc.killed


def test_any_other_dialog_still_ends_the_render(monkeypatch):
    result, proc = run(monkeypatch, polls=5, dialogs=[SCAN, ERROR])
    assert result["ok"] is False
    assert result["dialog"]["title"] == "Missing plugins"
    assert proc.killed


def test_a_plugin_scan_that_never_ends_is_a_hang(monkeypatch):
    result, proc = run(monkeypatch, polls=1000, dialogs=[SCAN], step=10.0, scan_limit=100.0)
    assert result["ok"] is False
    assert "plugin scan" in result["error"]
    assert proc.killed


def test_the_delay_countdown_without_a_title_is_progress(monkeypatch):
    result, proc = run(monkeypatch, polls=5, dialogs=[UNTITLED_COUNTDOWN])
    assert result["ok"] is True
    assert not proc.killed


def test_an_untitled_dialog_with_other_text_still_ends_the_render(monkeypatch):
    result, proc = run(monkeypatch, polls=5, dialogs=[UNTITLED_COUNTDOWN, UNTITLED_ERROR])
    assert result["ok"] is False
    assert result["dialog"]["labels"] == ["Could not load Foo.vst3"]
    assert proc.killed


def test_the_countdown_text_alone_is_not_enough(monkeypatch):
    result, proc = run(monkeypatch, polls=5, dialogs=[UNTITLED_COUNTDOWN_TEXT_OTHER_BUTTONS])
    assert result["ok"] is False
    assert proc.killed


def test_a_countdown_that_never_ends_meets_the_overall_timeout(monkeypatch):
    result, proc = run(monkeypatch, polls=1000, dialogs=[UNTITLED_COUNTDOWN], step=10.0, timeout=50.0)
    assert result["ok"] is False
    assert "still running after 50 s" in result["error"]
    assert proc.killed


def test_the_overall_timeout_still_applies(monkeypatch):
    result, proc = run(monkeypatch, polls=1000, dialogs=[], step=10.0, timeout=50.0)
    assert result["ok"] is False
    assert "still running after 50 s" in result["error"]
    assert proc.killed
