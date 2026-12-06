import json
import subprocess

def show_tooltip2(
    title: str,
    icon: str = "",
    screens: list[str] | None = None,
    duration: str = "2s",
) -> None:
    if screens is None:
        screens = ["0"]

    items = [
        {"text": icon, "class": "icon"},
        {"text": title, "class": "value-pill"},
    ]
    payload = json.dumps(items)

    # 1. Atualiza a variável no Eww antes de abrir
    subprocess.run(
        ["eww", "update", f"tooltip_left_items={payload}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. Abre o tooltip_left em todos os monitores simultaneamente
    processes = [
        subprocess.Popen(
            [
                "eww", "open", "tooltip_left",
                "--id", f"left_{screen}",
                "--screen", screen,
                "--duration", duration,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for screen in screens
    ]

    for proc in processes:
        proc.wait()
