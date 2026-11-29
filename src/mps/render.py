"""Render a saved REAPER project in a separate REAPER process.

By default a new process opens the project with reaper/mps_render.lua, which renders with the settings saved in the
project, waits a few seconds and quits through REAPER's Quit action. `reaper -newinst -renderproject` (mode
"renderproject") renders and exits at once, which with Kontakt loaded ended every process with exit code 0xC000000D
although the files were complete. Waiting before quitting avoided it (docs/render-standard.md). The environment
variable MPS_ROLE=render keeps the bridge from starting in the render process.

A missing plugin or another load error makes the render process show a dialog and wait. While the process runs, its
dialogs are checked every half second, and the first one that isn't part of a normal render is reported with its text
and the process ended, so a failure takes seconds instead of the whole timeout.

A process that ends with any other exit code than 0 isn't counted as a normal render, even with complete files.
`mps render` reports `files_ok` and `abnormal_exit` separately.
"""

import json
import os
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path

# The render standard for anything measured or compared (docs/render-standard.md). Float keeps peaks above 0 dBFS,
# and dither, normalization and the other postprocessing would change the samples between versions.
STANDARD = {"format": "wav32f", "srate": 44100, "channels": 2, "speed": 0, "project_srate": 44100}
NO_POSTPROCESSING = 4 << 16  # RENDER_NORMALIZE flag that disables normalize, limit, fades, trim and pad
DITHER_ON = 1 | 2  # RENDER_DITHER flags for dither and noise shaping on the master mix
INSTRUMENT_PREFIXES = ("VSTi:", "VST3i:", "CLAPi:", "AUi:", "DXi:")


def deviations(settings: dict, plugins: list[dict] = ()) -> list[str]:
    """How a project's saved render settings and plugins (from rpp.read) differ from the standard."""
    out = [f"{k} is {settings.get(k)!r}, the standard is {v!r}" for k, v in STANDARD.items() if settings.get(k) != v]
    norm = settings.get("normalize") or 0
    if norm and not norm & NO_POSTPROCESSING:
        out.append(f"render postprocessing is on (RENDER_NORMALIZE {norm})")
    if (settings.get("dither") or 0) & DITHER_ON:
        out.append(f"dither is on (RENDER_DITHER {settings.get('dither')})")
    # Ample Guitar and EZbass rendered silence when the render started before they had loaded their samples
    loaders = [p["name"] for p in plugins if p["name"].startswith(INSTRUMENT_PREFIXES) and "(Cockos)" not in p["name"]]
    if loaders and not settings.get("fx_delay"):
        out.append(f"instruments that load samples ({', '.join(loaders)}) render without fx_delay")
    if settings.get("bounds") != 0:
        out.append(f"bounds are {settings.get('bounds')!r}, the standard is explicit start and end (0)")
    return out


def targets(settings: dict) -> list[Path]:
    """The file a project's saved settings render to, when it can be told without REAPER.

    The bridge sets a directory and a plain name, which REAPER saves joined in RENDER_FILE. A pattern with wildcards
    (such as $project) only REAPER expands, so it gives nothing here and the caller's --expect list has to name it.
    """
    file, pattern = settings.get("file") or "", settings.get("pattern") or ""
    ext = {"wav16": ".wav", "wav24": ".wav", "wav32f": ".wav"}.get(settings.get("format") or "")
    if not file or not ext:
        return []
    if not pattern:
        p = Path(file)
        return [p if p.suffix.lower() == ext else p.with_name(p.name + ext)]
    if any(c in pattern for c in "$*?"):
        return []
    return [Path(file) / (pattern + ext)]


def _same(a: str | Path, b: str | Path) -> bool:
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def record_owner(path: Path, extra_records: Sequence[Path] = ()) -> str | None:
    """The project a file was rendered from, by the render record written next to it or by one of `extra_records`
    whose checks list the file. None when no record says so."""
    for rec in [path.with_suffix(".render.json"), *extra_records]:
        try:
            data = json.loads(Path(rec).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        listed = any(_same(c.get("path", ""), path) for c in data.get("checks", []) if c.get("path"))
        if listed or _same(rec, path.with_suffix(".render.json")):
            owner = (data.get("project") or {}).get("path")
            if owner:
                return owner
    return None


def preflight(
    project: Path,
    settings: dict,
    media: Sequence[str],
    expect: Sequence[str],
    *,
    overwrite: bool = False,
    replace: Sequence[str] = (),
    records: Sequence[Path] = (),
) -> dict:
    """Checks made before a render starts, so a project copied into a variant can't write over another render.

    A render writes over its target without asking, and a project saved under a new name keeps the render path of the
    one it came from. Refused, with nothing deleted:
    - a relative RENDER_FILE, since REAPER and this command may not resolve it from the same folder, so the file
      checked here and the file written could differ;
    - a file the project renders to that --expect doesn't name (the inherited render path);
    - a media file of the project that exists neither at its path (a relative one taken from the project's folder)
      nor in the project's folder under the same name, which would stop the render at REAPER's missing file dialog;
    - an existing target without --overwrite;
    - with --overwrite, an existing target whose render record names another project, or that has no record, unless
      it is named in --replace;
    - a read-only target, always.
    Returns the refusals, the files that may be deleted before rendering and the media written as relative paths.
    """
    errors, existing, delete = [], [], []
    rf = settings.get("file") or ""
    if rf and not Path(rf).is_absolute():
        errors.append(
            f"RENDER_FILE is relative ({rf}). REAPER may not resolve it from the working folder, so --expect and the"
            " overwrite check could name another file. Save the project with an absolute render path"
        )
    outs = targets(settings)
    if outs and expect:
        for t in outs:
            if not any(_same(t, e) for e in expect):
                errors.append(
                    f"the project renders to {t}, which --expect doesn't name. A project saved under a new name keeps"
                    " the render path of the one it came from"
                )
    missing, relative = [], []
    for m in media:
        p = Path(m)
        if not p.is_absolute():
            relative.append(m)
            p = project.parent / p
        if not p.exists() and not (project.parent / p.name).exists():
            missing.append(m)
    if missing:
        errors.append(f"media files not found: {', '.join(missing)}")
    seen: list[Path] = []
    for p in [*outs, *map(Path, expect)]:
        if p.exists() and not any(_same(p, q) for q in seen):
            seen.append(p)
    for p in seen:
        existing.append(str(p))
        named = any(_same(p, r) for r in replace)
        if not os.access(p, os.W_OK):
            errors.append(f"{p} is read-only and is never replaced")
        elif named:
            delete.append(str(p))
        elif not overwrite:
            errors.append(f"{p} exists, pass --overwrite to replace it")
        else:
            owner = record_owner(p, records)
            if owner is None:
                errors.append(
                    f"{p} has no render record naming its project. Name it with --replace to replace it on purpose"
                )
            elif not _same(owner, project):
                errors.append(
                    f"{p} was rendered from {owner}, not from this project. Name it with --replace to replace it"
                )
            else:
                delete.append(str(p))
    return {"ok": not errors, "errors": errors, "existing": existing, "delete": delete, "relative_media": relative}


def expected_seconds(settings: dict) -> float | None:
    """The length a render with explicit bounds should have, with its tail when the tail applies to them."""
    if settings.get("bounds") != 0 or settings.get("start") is None or settings.get("end") is None:
        return None
    tail = settings.get("tail_ms", 0) / 1000 if settings.get("tail_flag", 0) & 1 else 0.0
    return settings["end"] - settings["start"] + tail


# Dialogs a normal render shows, which must not count as failures. The render's progress window, the countdown
# REAPER shows when a project asks to wait for FX to load samples before rendering (RENDER_DELAY), the progress of
# building peak files for audio items whose files are new (as a DI rendered just before re-amping it), and the check of
# the plugin folders a REAPER process runs when it starts. That check usually ends before its window shows, but with
# about 2.5 GB of memory free it stayed up long enough to be seen, and the render was ended before it began.
PROGRESS_DIALOGS = ("Rendering to file", "Render Queue Delay", "Building Peaks", "Scanning VST plugins")
# A plugin scan that never ends is still a hang, so its window may stay up at most this many seconds in a row before the
# render is ended with its own error. The overall timeout applies as well.
SCAN_DIALOG = "Scanning VST plugins"
SCAN_LIMIT = 300.0
# The delay countdown ("Render will begin in:", with "Render now" and "Cancel") is titled "Render Queue Delay", but it
# was once listed right after it was created, before its title was set, and the render was ended. Without a title it
# is told apart by its own text and buttons together. An untitled dialog with anything else still ends the render.
COUNTDOWN_LABEL = "Render will begin in"
COUNTDOWN_BUTTONS = {"Render now", "Cancel"}


def _untitled_countdown(d: dict) -> bool:
    return (
        not d["title"]
        and any(str(label).startswith(COUNTDOWN_LABEL) for label in d["labels"])
        and COUNTDOWN_BUTTONS <= set(d["buttons"])
    )


def reaper_exe() -> Path:
    env = os.environ.get("MPS_REAPER_EXE")
    return Path(env) if env else Path(r"C:\Program Files\REAPER (x64)\reaper.exe")


RENDER_SCRIPT = Path(__file__).resolve().parents[2] / "reaper" / "mps_render.lua"
WM_SETTEXT = 0x000C


# the render log is <project>.mps-render.json, and mps_render.lua names its temporary project after it
TEMP_SUFFIX = ".mps-render.json.empty.rpp"


def reaper_ini() -> Path | None:
    """REAPER's settings file, which every REAPER process, a render process too, rewrites when it quits."""
    env = os.environ.get("MPS_REAPER_RESOURCE")
    base = Path(env) if env else Path(os.environ.get("APPDATA", "")) / "REAPER"
    path = base / "reaper.ini"
    return path if path.is_file() else None


def _ini_lines(path: Path) -> list[str]:
    # bytes that aren't UTF-8 survive the round trip, and keepends keeps the file's own line breaks
    return path.read_bytes().decode("utf-8", "surrogateescape").splitlines(keepends=True)


def _ini_write(path: Path, lines: list[str]) -> None:
    path.write_bytes("".join(lines).encode("utf-8", "surrogateescape"))


def _section(lines: list[str], name: str) -> tuple[int, int] | None:
    """Index of the first line after the section header and of the next header, matching the name in any case."""
    start = None
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            if start is not None:
                return start, i
            if s[1:-1].lower() == name.lower():
                start = i + 1
    return (start, len(lines)) if start is not None else None


def last_project(path: Path) -> str | None:
    """The `lastproject` value of the [reaper] section, or None when the key isn't there."""
    lines = _ini_lines(path)
    sec = _section(lines, "reaper")
    if sec is None:
        return None
    for line in lines[sec[0] : sec[1]]:
        key, sep, value = line.partition("=")
        if sep and key.strip().lower() == "lastproject":
            return value.rstrip("\r\n")
    return None


def project_tabs(path: Path) -> list[str]:
    """The project tabs REAPER reopens at startup, `projecttab1` to `projecttab<projecttabs>` of the [reaper] section."""
    lines = _ini_lines(path)
    sec = _section(lines, "reaper")
    values, count = {}, 0
    for line in lines[sec[0] : sec[1]] if sec else []:
        key, sep, value = line.partition("=")
        k = key.strip().lower()
        if sep and k == "projecttabs" and value.strip().isdigit():
            count = int(value.strip())
        elif sep and k.startswith("projecttab") and k[10:].isdigit():
            values[int(k[10:])] = value.rstrip("\r\n")
    return [values.get(n, "") for n in range(1, count + 1)]


def restore_after_render(
    path: Path, before: str | None, temp_project: Path, tabs_before: list[str] | None = None
) -> dict:
    """Put back REAPER's last project and open tabs, and drop the render's temporary project from what it reopens.

    Before quitting, the render script opens an empty temporary project and deletes it (mps_render.lua), and the render
    process then records that file as `lastproject`, as its only open tab (`projecttab1`, `projecttabs=1`) and in
    [Recent], and once as `faultyproject`. With "open last project on startup" or "open last project tabs", the next
    REAPER started normally tried to open the deleted file and stopped at an error dialog. That happened whenever the
    render process was the last REAPER to write the file, as when the REAPER in use was ended by killing it, which
    writes nothing. Only these keys are touched, the tabs and `faultyproject` only when they name a temporary file, and
    the file is written only when something changed. Tabs come back from `tabs_before` (the list read before the
    render) without temporary files, and entries left by earlier renders go too, since every one names a file that was
    deleted (TEMP_SUFFIX).
    """
    lines = _ini_lines(path)
    changed = {
        "lastproject_restored": False,
        "recent_removed": 0,
        "tabs_restored": False,
        "faultyproject_removed": False,
    }
    temp = str(temp_project).lower()

    def is_temp(value: str) -> bool:
        v = value.strip().lower()
        return bool(v) and (v == temp or v.endswith(TEMP_SUFFIX))

    drop = set()
    tabs_now = project_tabs(path)
    sec = _section(lines, "reaper")
    if sec is not None and any(is_temp(v) for v in tabs_now):
        keep = [v for v in (tabs_now if tabs_before is None else tabs_before) if v.strip() and not is_temp(v)]
        count_at, seen = None, set()
        for i in range(*sec):
            key, sep, value = lines[i].partition("=")
            k = key.strip().lower()
            end = lines[i][len(lines[i].rstrip("\r\n")) :]
            if sep and k == "projecttabs":
                lines[i] = f"{key}={len(keep)}{end}"
                count_at = i
            elif sep and k.startswith("projecttab") and k[10:].isdigit():
                n = int(k[10:])
                seen.add(n)
                if n <= len(keep):
                    lines[i] = f"{key}={keep[n - 1]}{end}"
                elif is_temp(value):
                    lines[i] = f"{key}={end}"
        missing = [n for n in range(1, len(keep) + 1) if n not in seen]
        if missing and count_at is not None:
            end = lines[count_at][len(lines[count_at].rstrip("\r\n")) :] or "\r\n"
            lines[count_at + 1 : count_at + 1] = [f"projecttab{n}={keep[n - 1]}{end}" for n in missing]
        changed["tabs_restored"] = True
        sec = _section(lines, "reaper")
    if sec is not None:
        for i in range(*sec):
            key, sep, value = lines[i].partition("=")
            if sep and key.strip().lower() == "faultyproject" and is_temp(value):
                drop.add(i)
                changed["faultyproject_removed"] = True
    if sec is not None:
        for i in range(*sec):
            key, sep, value = lines[i].partition("=")
            if sep and key.strip().lower() == "lastproject":
                if value.rstrip("\r\n") != before:
                    if before is None:
                        drop.add(i)
                    else:
                        lines[i] = f"{key}={before}{lines[i][len(lines[i].rstrip(chr(13) + chr(10))) :]}"
                    changed["lastproject_restored"] = True
                break
    sec = _section(lines, "Recent")
    if sec is not None:
        others = []
        for i in range(*sec):
            key, sep, value = lines[i].partition("=")
            k = key.strip()
            if sep and k.lower().startswith("recent") and k[6:].isdigit():
                if is_temp(value):
                    drop.add(i)
                    changed["recent_removed"] += 1
                else:
                    others.append((i, len(k) - 6, value))
        if changed["recent_removed"]:
            # the entries are numbered from 1 with no gap, so the ones after a removed entry move up
            for n, (i, width, value) in enumerate(others, start=1):
                lines[i] = f"recent{n:0{width}d}={value}"
    if any(changed.values()):
        _ini_write(path, [x for i, x in enumerate(lines) if i not in drop])
    return changed


def _answer_delay(windows, d: dict, fx_delay: float) -> bool:
    """In a process started with a script, a project with RENDER_DELAY asks for the delay with an empty field and OK.
    Fill in the project's own delay and confirm, so the wait is the one the project asks for."""
    edit = next((k["hwnd"] for k in d["_kids"] if k["class"] == "Edit"), None)
    if edit is None or "OK" not in d["buttons"]:
        return False
    windows.user32.SendMessageW(edit, WM_SETTEXT, 0, f"{fx_delay:g}")
    return windows.press(d, "OK")


def render_project(
    project: str | Path,
    *,
    timeout: float = 600.0,
    mode: str = "script",
    settle: float = 3.0,
    fx_delay: float = 0.0,
) -> dict:
    # imported here because it loads Windows libraries, while the rest of the package also runs on Linux in CI
    from mps import windows

    # absolute, because the render record is written next to the project by a REAPER process that works from another
    # folder, so a relative path left the record where this process didn't look
    project = Path(project).resolve()
    if not project.is_file():
        return {"ok": False, "error": f"project not found: {project}"}
    if mode == "script":
        cmd = [str(reaper_exe()), "-newinst", "-nosplash", str(project), str(RENDER_SCRIPT)]
    elif mode == "renderproject":
        cmd = [str(reaper_exe()), "-newinst", "-nosplash", "-renderproject", str(project)]
    else:
        return {"ok": False, "error": f"unknown render mode {mode!r}"}
    # what the render script saw when it rendered (its tempo above all), written next to the project
    log = project.with_name(project.name + ".mps-render.json")
    log.unlink(missing_ok=True)
    env = {
        **os.environ,
        "MPS_ROLE": "render",
        "MPS_RENDER_SETTLE": f"{settle:g}",
        "MPS_RENDER_PROJECT": str(project.resolve()),
        "MPS_RENDER_LOG": str(log),
    }
    ini = reaper_ini()
    before = last_project(ini) if ini else None
    tabs_before = project_tabs(ini) if ini else None
    try:
        result = _run(cmd, env, log, mode, timeout, fx_delay, windows)
    finally:
        # the render process records its temporary project as REAPER's last project and open tab when it quits
        restored = restore_after_render(ini, before, Path(str(log) + ".empty.rpp"), tabs_before) if ini else None
    result["reaper_ini"] = restored
    return result


def _run(
    cmd: list[str],
    env: dict,
    log: Path,
    mode: str,
    timeout: float,
    fx_delay: float,
    windows,
    scan_limit: float = SCAN_LIMIT,
) -> dict:
    start = time.time()
    proc = subprocess.Popen(cmd, env=env)
    answered = False
    scan_since = None
    base = {"mode": mode, "started": start, "pid": proc.pid}
    while proc.poll() is None:
        now = time.time()
        if now - start > timeout:
            proc.kill()
            return {"ok": False, "error": f"render process still running after {timeout:.0f} s, killed", **base}
        found = []
        scanning = False
        for d in windows.dialogs(pid=proc.pid):
            if d["title"].startswith("Render Queue Delay") and "OK" in d["buttons"]:
                if not answered:
                    answered = _answer_delay(windows, d, fx_delay)
                continue
            if d["title"].startswith(SCAN_DIALOG):
                scanning = True
            if _untitled_countdown(d):
                continue
            if not d["title"].startswith(PROGRESS_DIALOGS):
                found.append(d)
        scan_since = (scan_since or now) if scanning else None
        if scan_since is not None and now - scan_since > scan_limit:
            proc.kill()
            return {"ok": False, "error": f"plugin scan window still open after {scan_limit:.0f} s, killed", **base}
        if found:
            d = found[0]
            proc.kill()
            return {
                "ok": False,
                "error": "the render process opened a dialog and was ended",
                "dialog": {"title": d["title"], "labels": d["labels"], "buttons": d["buttons"]},
                **base,
            }
        time.sleep(0.5)
    code = proc.returncode
    seen = None
    if mode == "script":
        try:
            seen = json.loads(log.read_text(encoding="utf-8", errors="replace"))
        except (FileNotFoundError, json.JSONDecodeError):
            seen = {"error": "the render script left no record"}
        log.unlink(missing_ok=True)
    return {
        "ok": True,
        "returncode": code,
        "returncode_hex": f"0x{code & 0xFFFFFFFF:08X}",
        "seconds": round(time.time() - start, 2),
        "seen": seen,
        **base,
    }
