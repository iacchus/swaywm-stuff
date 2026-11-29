import subprocess

def show_tooltip(title: str, details: str = "", seconds: float = 1.0) -> None:

    markup = f"{title} {details}"

    subprocess.run(["eww", "update", f"tooltip_markup={markup}"], check=True)
    subprocess.run(["eww", "open", "tooltip", "--duration",
                    f"{float(seconds)}s"], check=True)
