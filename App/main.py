import base64
import io
from pathlib import Path

from nicegui import run, ui
from PIL import Image, ImageOps

from detector import detect
from notes import stack_html

# Währung: (Name, Kurs = Einheiten pro 1 €, Beschriftung, Scheine)
# Kurse: Referenzkurse der EZB vom 14.12.2026
CURRENCIES = {
    "eur": ("Euro", 1.0, "{} €", [5, 10, 20, 50, 100, 200, 500]),
    "usd": ("US-Dollar", 1.0754, "${}", [1, 5, 10, 20, 50, 100]),
    "gbp": ("Britisches Pfund", 0.83538, "£{}", [5, 10, 20, 50]),
}

count_labels = {}
note_views = {}
sum_labels = {}
photos = {"original": "", "boxed": ""}


def amount(value, code):
    return CURRENCIES[code][2].format(f"{value:.2f}".replace(".", ","))


def show_counts(detections):
    total_eur = 0
    for code, (name, rate, label, notes) in CURRENCIES.items():
        total = 0
        for value in notes:
            count = detections.count(f"{value}{code}")
            count_labels[code, value].set_text(f"{count} ×")
            note_views[code, value].set_content(stack_html(code, value, count))
            total += value * count
        sum_labels[code].set_text(amount(total, code))
        total_eur += total / rate
    total_label.set_text("Gesamtsumme: " + amount(total_eur, "eur"))


def show_image():
    image.set_source(photos["boxed"] if box_switch.value else photos["original"])


async def process(data):
    original = "data:image/jpeg;base64," + base64.b64encode(data).decode()
    photos.update(original=original, boxed=original)  # sofort anzeigen, Rahmen folgen
    show_image()
    photo = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    detections, boxed = await run.io_bound(detect, photo)
    photos["boxed"] = boxed
    show_image()
    show_counts(detections)


async def handle_upload(e):
    data = await e.file.read()
    upload.reset()  # Warteschlange leeren, damit sofort das nächste Bild gewählt werden kann
    await process(data)


async def open_camera():
    camera_dialog.open()
    error = await ui.run_javascript("camera.start()", timeout=60)  # Rückgabe: "" oder Name des Kamera-Fehlers
    if error:
        ui.notify(f"Kamera nicht verfügbar ({error})", type="negative")
        camera_dialog.close()


async def handle_photo(e):
    camera_dialog.close()
    await process(base64.b64decode(e.args.split(",")[1]))


def reset():
    photos.update(original="", boxed="")
    show_image()
    upload.reset()
    show_counts([])


ui.add_head_html("<script>" + (Path(__file__).parent / "camera.js").read_text(encoding="utf-8") + "</script>")
ui.on("photo", handle_photo)

with ui.dialog().on("hide", lambda: ui.run_javascript("camera.stop()")) as camera_dialog, ui.card():
    ui.html('<video id="camera-video" muted playsinline style="width:100%;max-width:640px;max-height:70vh;background:#000"></video>', sanitize=False)
    with ui.row():
        ui.button("Foto aufnehmen", icon="photo_camera", on_click=lambda: ui.run_javascript("camera.take()"))
        ui.button("Abbrechen", on_click=camera_dialog.close).props("flat")

ui.label("Money Recognition Tool").classes("text-h5")

with ui.row().classes("w-full no-wrap"):

    with ui.column().classes("shrink-0"):
        upload = ui.upload(auto_upload=True, on_upload=handle_upload).props('accept="image/*"').classes("hidden")
        with ui.row():
            ui.button("Bild hochladen", icon="upload").on(
                "click", js_handler=f"() => document.getElementById('{upload.html_id}').querySelector('input').click()")
            ui.button("Live-Modus", icon="videocam", on_click=open_camera)
        box_switch = ui.switch("Rahmen anzeigen", on_change=show_image)
        image = ui.image().props("fit=contain").classes("w-[448px] h-[448px] bg-grey-2")  # fester Rahmen, Hoch- und Querformat gleich groß

    with ui.column().classes("grow"):
        for code, (name, rate, label, notes) in CURRENCIES.items():
            with ui.row().classes("items-baseline gap-3"):
                ui.label(name).classes("text-h6")
                sum_labels[code] = ui.label()
            with ui.row().classes("gap-3 items-end"):
                for value in notes:
                    with ui.column().classes("items-center gap-1"):
                        note_views[code, value] = ui.html(sanitize=False)
                        count_labels[code, value] = ui.label()
        total_label = ui.label().classes("text-h5")
        rates = " = ".join(f"{CURRENCIES[code][1]} {code.upper()}".replace(".", ",") for code in ("usd", "gbp"))
        ui.label(f"Kurse der EZB vom 14.12.2026: 1 € = {rates}").classes("text-caption")
        ui.button("Neu zählen", icon="refresh", on_click=reset)

show_counts([])

certs = Path(__file__).parent.parent / "certs"  # mit Zertifikat läuft die App über HTTPS (nötig für die Kamera am Handy)
https = {"ssl_certfile": certs / "cert.pem", "ssl_keyfile": certs / "key.pem"} if (certs / "cert.pem").exists() else {}

ui.run(title="Money Recognition Tool", **https)
