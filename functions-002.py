import json
import subprocess
import threading


_close_timer: threading.Timer | None = None


def _close_tooltips(screens: list[str]) -> None:
    for screen in screens:
        subprocess.Popen(
            ["eww", "close", f"left_{screen}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def show_tooltip2(
    title: str,
    icon: str = "",
    screens: list[str] | None = None,
    duration: float = 2.0,
) -> None:
    global _close_timer
    if screens is None:
        screens = ["0"]

    # Cancela o timer anterior se você trocou de janela antes dos 2s
    if _close_timer is not None:
        _close_timer.cancel()

    items = [
        {"text": icon, "class": "icon"},
        {"text": title, "class": "value-pill"},
    ]
    payload = json.dumps(items)

    # 1. Atualiza o texto
    subprocess.run(
        ["eww", "update", f"tooltip_left_items={payload}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. Abre sem --duration (se já estiver aberto, o Eww apenas mantém na tela)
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

    # 3. Agenda o fechamento limpo para daqui a 2 segundos
    _close_timer = threading.Timer(duration, _close_tooltips, args=[screens])
    _close_timer.start()
#  def show_tooltip2(
#      title: str,
#      icon: str = "",
#      screens: list[str] | None = None,
#      duration: str = "2s",
#  ) -> None:
#      if screens is None:
#          screens = ["0"]
#
#      items = [
#          {"text": icon, "class": "icon"},
#          {"text": title, "class": "value-pill"},
#      ]
#      payload = json.dumps(items)
#
#      # 1. Atualiza a variável no Eww antes de abrir
#      subprocess.run(
#          ["eww", "update", f"tooltip_left_items={payload}"],
#          stdout=subprocess.DEVNULL,
#          stderr=subprocess.DEVNULL,
#      )
#
#      # 2. Abre o tooltip_left em todos os monitores simultaneamente
#      processes = [
#          subprocess.Popen(
#              [
#                  "eww", "open", "tooltip_left",
#                  "--id", f"left_{screen}",
#                  "--screen", screen,
#                  "--duration", duration,
#              ],
#              stdout=subprocess.DEVNULL,
#              stderr=subprocess.DEVNULL,
#          )
#          for screen in screens
#      ]
#
#      for proc in processes:
#          proc.wait()
