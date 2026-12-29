import subprocess
import threading

_close_timer: threading.Timer | None = None
_timer_gen: int = 0
_open_ids: list[str] = []
_lock = threading.Lock()


def _eww_run(args: list[str], timeout: float = 2.0) -> subprocess.CompletedProcess[str] | None:
    """Execute an eww CLI command synchronously with a bounded timeout."""
    try:
        return subprocess.run(
            ["eww", *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.SubprocessError:
        return None


def _get_active_windows() -> dict[str, str]:
    """Return a mapping of {window_id: window_name} currently open in eww."""
    res = _eww_run(["active-windows"])
    if not res or res.returncode != 0:
        return {}
    windows: dict[str, str] = {}
    for line in res.stdout.splitlines():
        if ":" in line:
            wid, wname = line.split(":", 1)
            windows[wid.strip()] = wname.strip()
    return windows


def _is_temp_left_id(wid: str, wname: str) -> bool:
    """Return True for daemon-managed temporary tooltip_left IDs (e.g. left_0, left_1)."""
    return wname == "tooltip_left" and wid.startswith("left_") and wid.removeprefix("left_").isdigit()


def _has_permanent_left_windows(active_windows: dict[str, str]) -> bool:
    """Return True when external tooltip_left instances (e.g. left_eDP-1) are open."""
    for wid, wname in active_windows.items():
        if wname == "tooltip_left" and not _is_temp_left_id(wid, wname):
            return True
    return False


def _collect_temp_left_ids(active_windows: dict[str, str]) -> list[str]:
    """Return all active temporary tooltip_left IDs (tracked or orphaned)."""
    tracked = set(_open_ids)
    return [
        wid
        for wid, wname in active_windows.items()
        if wid in tracked or _is_temp_left_id(wid, wname)
    ]


def _close_tooltips(expected_gen: int) -> None:
    """Close daemon-managed tooltip_left instances if no newer update superseded this timer."""
    global _open_ids
    with _lock:
        if expected_gen != _timer_gen:
            return
        active_windows = _get_active_windows()
        ids_to_close = _collect_temp_left_ids(active_windows)
        _open_ids = []
        if ids_to_close:
            _eww_run(["close", *ids_to_close])


def hide_tooltip2() -> None:
    """Hide tooltip_left visually while keeping external ($mod+d) windows open."""
    global _close_timer, _timer_gen, _open_ids
    with _lock:
        _timer_gen += 1
        if _close_timer is not None:
            _close_timer.cancel()
            _close_timer = None
        _eww_run(["update", "tooltip_left_visible=false"])
        # Close all temporary daemon-managed windows (including orphaned left_0/left_1);
        # keep permanent ($mod+d) windows open.
        active_windows = _get_active_windows()
        to_close = _collect_temp_left_ids(active_windows)
        _open_ids = []
        if to_close:
            _eww_run(["close", *to_close])


def show_tooltip2(
    title: str,
    icon: str = "",
    screens: list[str] | None = None,
    duration: float = 2.0,
    open_windows: bool = True,
) -> None:
    """Update tooltip_left content/visibility and manage temporary screen instances."""
    global _close_timer, _timer_gen, _open_ids
    if screens is None:
        screens = ["0"]
    if not screens:
        return

    with _lock:
        _timer_gen += 1
        current_gen = _timer_gen
        if _close_timer is not None:
            _close_timer.cancel()
            _close_timer = None

        # 1. Update text and visibility synchronously
        _eww_run([
            "update",
            f"tooltip_left_icon={icon}",
            f"tooltip_left_title={title}",
            "tooltip_left_visible=true",
        ])

        active_windows = _get_active_windows()

        # If permanent ($mod+d) windows are open, do not open/close temporary left_0/left_1
        if _has_permanent_left_windows(active_windows):
            leftover = _collect_temp_left_ids(active_windows)
            _open_ids = []
            if leftover:
                _eww_run(["close", *leftover])
            return

        if not open_windows:
            return

        # 2. Open only temporary window IDs that are not already open
        desired_ids = [f"left_{screen}" for screen in screens]
        stale_ids = [
            wid
            for wid in _collect_temp_left_ids(active_windows)
            if wid not in desired_ids
        ]
        if stale_ids:
            _eww_run(["close", *stale_ids])

        for screen in screens:
            wid = f"left_{screen}"
            if wid not in active_windows:
                _eww_run([
                    "open", "tooltip_left",
                    "--id", wid,
                    "--screen", screen,
                ])

        _open_ids = desired_ids

        # 3. Schedule auto-close guarded by generation token
        _close_timer = threading.Timer(duration, _close_tooltips, args=[current_gen])
        _close_timer.daemon = True
        _close_timer.start()
