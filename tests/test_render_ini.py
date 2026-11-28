"""The settings REAPER keeps in reaper.ini come back after a render process quits."""

from pathlib import Path

from mps import render

INI = (
    "[reaper]\r\n"
    "afxcfg=0\r\n"
    "lastproject=C:\\work\\song.rpp\r\n"
    "maxrecent=50\r\n"
    "[Recent]\r\n"
    "recent01=C:\\work\\song.rpp.mps-render.json.empty.rpp\r\n"
    "recent02=C:\\work\\song.rpp\r\n"
    "recent03=C:\\work\\other.rpp\r\n"
    "[REAPER-fxadd]\r\n"
    "x=1\r\n"
)


def _write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "reaper.ini"
    p.write_bytes(text.encode("utf-8"))
    return p


NONE = {"lastproject_restored": False, "recent_removed": 0, "tabs_restored": False, "faultyproject_removed": False}
TEMP = "C:\\work\\song.rpp.mps-render.json.empty.rpp"
TABS = (
    "[reaper]\r\n"
    "lastproject=C:\\work\\song.rpp\r\n"
    f"projecttab1={TEMP}\r\n"
    "projecttabs=1\r\n"
    "wnd_x=16\r\n"
    "projecttab2=C:\\work\\old.rpp\r\n"
    f"faultyproject={TEMP}\r\n"
    "[Recent]\r\n"
    "recent01=C:\\work\\song.rpp\r\n"
)


def test_last_project_reads_the_reaper_section(tmp_path):
    assert render.last_project(_write(tmp_path, INI)) == "C:\\work\\song.rpp"


def test_project_tabs_reads_only_the_counted_tabs(tmp_path):
    assert render.project_tabs(_write(tmp_path, TABS)) == [TEMP]
    assert render.project_tabs(_write(tmp_path, INI)) == []


def test_restore_puts_back_the_open_tabs_and_drops_faultyproject(tmp_path):
    p = _write(tmp_path, TABS)
    changed = render.restore_after_render(p, "C:\\work\\song.rpp", Path(TEMP), ["C:\\work\\a.rpp", "C:\\work\\b.rpp"])
    text = p.read_bytes().decode("utf-8")
    assert changed == {**NONE, "tabs_restored": True, "faultyproject_removed": True}
    assert "empty.rpp" not in text
    # the first tab line is rewritten in place, the second one too, and nothing else moves
    assert "projecttab1=C:\\work\\a.rpp\r\nprojecttabs=2\r\nwnd_x=16\r\nprojecttab2=C:\\work\\b.rpp\r\n[Recent]" in text
    assert render.project_tabs(p) == ["C:\\work\\a.rpp", "C:\\work\\b.rpp"]


def test_restore_adds_tab_lines_that_were_missing(tmp_path):
    p = _write(tmp_path, TABS.replace("projecttab2=C:\\work\\old.rpp\r\n", ""))
    render.restore_after_render(
        p, "C:\\work\\song.rpp", Path(TEMP), ["C:\\work\\a.rpp", "C:\\work\\b.rpp", "C:\\work\\c.rpp"]
    )
    assert render.project_tabs(p) == ["C:\\work\\a.rpp", "C:\\work\\b.rpp", "C:\\work\\c.rpp"]


def test_restore_without_a_saved_tab_list_opens_no_tab(tmp_path):
    p = _write(tmp_path, TABS)
    changed = render.restore_after_render(p, "C:\\work\\song.rpp", Path(TEMP))
    assert changed["tabs_restored"] is True
    assert render.project_tabs(p) == []
    assert "projecttab1=\r\n" in p.read_bytes().decode("utf-8")


def test_restore_leaves_tabs_without_temporary_files_alone(tmp_path):
    clean = TABS.replace(f"projecttab1={TEMP}", "projecttab1=C:\\work\\x.rpp").replace(f"faultyproject={TEMP}\r\n", "")
    p = _write(tmp_path, clean)
    before = p.read_bytes()
    assert render.restore_after_render(p, "C:\\work\\song.rpp", Path(TEMP), ["C:\\work\\other.rpp"]) == NONE
    assert p.read_bytes() == before


def test_restore_puts_back_the_last_project_and_drops_the_temporary_entry(tmp_path):
    temp = Path("C:\\work\\song.rpp.mps-render.json.empty.rpp")
    after_render = INI.replace("lastproject=C:\\work\\song.rpp", f"lastproject={temp}")
    p = _write(tmp_path, after_render)
    changed = render.restore_after_render(p, "C:\\work\\before.rpp", temp)
    text = p.read_bytes().decode("utf-8")
    assert changed == {**NONE, "lastproject_restored": True, "recent_removed": 1}
    assert "lastproject=C:\\work\\before.rpp\r\n" in text
    assert "empty.rpp" not in text
    # the other entries move up with no gap, and nothing else changes
    assert "recent01=C:\\work\\song.rpp\r\nrecent02=C:\\work\\other.rpp\r\n[REAPER-fxadd]" in text
    assert text.startswith("[reaper]\r\nafxcfg=0\r\n")
    assert text.endswith("x=1\r\n")


def test_restore_also_drops_temporary_entries_left_by_earlier_renders(tmp_path):
    old = INI.replace("recent03=C:\\work\\other.rpp", "recent03=D:\\old\\x.rpp.mps-render.json.empty.rpp")
    p = _write(tmp_path, old)
    changed = render.restore_after_render(p, "C:\\work\\song.rpp", Path("C:\\work\\song.rpp.mps-render.json.empty.rpp"))
    text = p.read_bytes().decode("utf-8")
    assert changed == {**NONE, "recent_removed": 2}
    assert "[Recent]\r\nrecent01=C:\\work\\song.rpp\r\n[REAPER-fxadd]" in text


def test_restore_leaves_an_unchanged_file_alone(tmp_path):
    clean = INI.replace("recent01=C:\\work\\song.rpp.mps-render.json.empty.rpp\r\n", "")
    p = _write(tmp_path, clean)
    before = p.read_bytes()
    changed = render.restore_after_render(p, "C:\\work\\song.rpp", Path("C:\\work\\song.rpp.mps-render.json.empty.rpp"))
    assert changed == NONE
    assert p.read_bytes() == before


def test_restore_removes_a_last_project_that_was_not_there_before(tmp_path):
    p = _write(tmp_path, INI)
    changed = render.restore_after_render(p, None, Path("C:\\elsewhere.rpp"))
    assert changed["lastproject_restored"] is True
    assert "lastproject" not in p.read_bytes().decode("utf-8")


def test_non_utf8_bytes_survive(tmp_path):
    p = tmp_path / "reaper.ini"
    p.write_bytes(b"[reaper]\r\nname=caf\xe9\r\nlastproject=a.rpp\r\n")
    render.restore_after_render(p, "b.rpp", Path("x.rpp"))
    assert p.read_bytes() == b"[reaper]\r\nname=caf\xe9\r\nlastproject=b.rpp\r\n"
