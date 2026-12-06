import json
import subprocess
import threading

_close_timer: threading.Timer | None = None
_is_open: bool = False
_lock = threading.Lock()


def _close_tooltips(screens: list[str]) -> None:
    global _is_open
    with _lock:
        _is_open = False
        ids = [f"left_{screen}" for screen in screens]
        # Fecha todos os IDs de uma vez + fallback pelo nome da janela
        subprocess.run(
            ["eww", "close", *ids],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def show_tooltip2(
    title: str,
    icon: str = "",
    screens: list[str] | None = None,
    duration: float = 2.0,
) -> None:
    global _close_timer, _is_open
    if screens is None:
        screens = ["0"]

    items = [
        {"text": icon, "class": "icon"},
        {"text": title, "class": "value-pill"},
    ]
    payload = json.dumps(items)

    with _lock:
        if _close_timer is not None:
            _close_timer.cancel()

        # 1. Atualiza o texto
        subprocess.run(
            ["eww", "update", f"tooltip_left_items={payload}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # 2. Abre apenas se estiver fechado (sem piscar)
        if not _is_open:
            _is_open = True
            for screen in screens:
                subprocess.Popen(
                    [
                        "eww", "open", "tooltip_left",
                        "--id", f"left_{screen}",
                        "--screen", screen,
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

        # 3. Inicia o timer para fechar após o timeout
        _close_timer = threading.Timer(duration, _close_tooltips, args=[screens])
        _close_timer.daemon = True
        _close_timer.start()
