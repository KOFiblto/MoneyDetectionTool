import base64
import io
from pathlib import Path

from nicegui import run, ui
from PIL import Image, ImageOps

from detector import CONFIDENCE, detect
from notes import stack_html

CAMERA_ERRORS = {
    "NoHTTPS": "Die Kamera braucht HTTPS. Nimm stattdessen „Bild hochladen“.",
    "NotAllowedError": "Der Kamera-Zugriff wurde nicht erlaubt.",
    "NotFoundError": "Keine Kamera gefunden.",
    "NotReadableError": "Die Kamera wird gerade von einem anderen Programm benutzt.",
}

# Währung: (Name, Kurs = Einheiten pro 1 €, Beschriftung, Scheine)
# Kurse: Referenzkurse der EZB vom 14.12.2026
CURRENCIES = {
    "eur": ("Euro", 1.0, "{} €", [5, 10, 20, 50, 100, 200]),
    "usd": ("US-Dollar", 1.0754, "${}", [1, 2, 5, 10, 20, 50, 100]),
    "gbp": ("Britisches Pfund", 0.83538, "£{}", [5, 10, 20, 50]),
}

count_labels = {}
note_views = {}
sum_labels = {}
photos = {"original": "", "boxed": "", "photo": None}  # photo: das Bild für eine neue Auswertung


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
    placeholder.set_visibility(not photos["original"])


def set_busy(busy, text=""):
    progress.classes(remove="invisible") if busy else progress.classes("invisible")  # Ladebalken ein/aus, ohne dass das Layout springt
    status.set_text(text)
    for control in (upload_button, camera_button, reset_button, confidence):
        control.set_enabled(not busy)


async def analyze():
    set_busy(True, "Wird ausgewertet …")
    try:
        detections, boxed = await run.io_bound(detect, photos["photo"], confidence.value / 100)
        photos["boxed"] = boxed
        show_image()
        show_counts(detections)
        if not detections:
            ui.notify("Keine Scheine erkannt", type="warning")
    finally:
        set_busy(False)


async def process(data):
    set_busy(True, "Wird ausgewertet …")
    try:
        photos["photo"] = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (OSError, ImportError):  # Datei ist kein lesbares Bild (Ultralytics meldet das teils als ImportError)
        ui.notify("Das Bild konnte nicht gelesen werden", type="negative")
        set_busy(False)
        return
    original = "data:image/jpeg;base64," + base64.b64encode(data).decode()
    photos.update(original=original, boxed=original)  # sofort anzeigen, Rahmen folgen
    show_image()
    await analyze()


async def change_confidence():
    if photos["photo"] is not None:  # dasselbe Foto mit der neuen Mindest-Sicherheit noch einmal auswerten
        await analyze()


async def handle_upload(e):
    data = await e.file.read()
    upload.reset()  # Warteschlange leeren, damit sofort das nächste Bild gewählt werden kann
    await process(data)


async def open_camera():
    take_button.disable()  # erst freigeben, wenn das Kamerabild da ist
    camera_dialog.open()
    try:
        error = await ui.run_javascript("camera.start()", timeout=60)
    except TimeoutError:  # Erlaubnis-Frage wurde nicht beantwortet
        error = "TimeoutError"
    if error == "cancelled":
        return
    if error:
        ui.notify(CAMERA_ERRORS.get(error, f"Kamera nicht verfügbar ({error})"), type="negative")
        camera_dialog.close()
    else:
        take_button.enable()


async def handle_photo(e):
    camera_dialog.close()
    await process(base64.b64decode(e.args.split(",")[1]))


def reset():
    photos.update(original="", boxed="", photo=None)
    show_image()
    upload.reset()
    show_counts([])


ui.add_head_html("<script>" + (Path(__file__).parent / "camera.js").read_text(encoding="utf-8") + "</script>")
ui.on("photo", handle_photo)

with ui.dialog().on("hide", lambda: ui.run_javascript("camera.stop()")) as camera_dialog, ui.card():
    ui.html('<video id="camera-video" muted playsinline style="width:100%;max-width:640px;max-height:70vh;background:#000"></video>', sanitize=False)
    with ui.row():
        take_button = ui.button("Foto aufnehmen", icon="photo_camera", on_click=lambda: ui.run_javascript("camera.take()"))
        ui.button("Abbrechen", on_click=camera_dialog.close).props("flat")

ui.label("Money Recognition Tool").classes("text-h5")

with ui.row().classes("w-full no-wrap"):

    with ui.column().classes("shrink-0"):
        upload = ui.upload(auto_upload=True, on_begin_upload=lambda: set_busy(True, "Wird hochgeladen …"), on_upload=handle_upload).props('accept="image/*"').classes("hidden")
        upload.on("failed", lambda: (set_busy(False), ui.notify("Hochladen fehlgeschlagen", type="negative")))
        with ui.row():
            upload_button = ui.button("Bild hochladen", icon="upload").on(
                "click", js_handler=f"() => document.getElementById('{upload.html_id}').querySelector('input').click()")
            camera_button = ui.button("Live-Modus", icon="videocam", on_click=open_camera)
        box_switch = ui.switch("Rahmen anzeigen", on_change=show_image)
        confidence_label = ui.label().classes("text-caption -mb-3")
        confidence = ui.slider(min=10, max=90, step=5, value=round(CONFIDENCE * 100)).props("label").classes("w-[448px]")
        confidence_label.bind_text_from(confidence, "value", lambda value: f"Mindest-Sicherheit: {value} %")
        confidence.on("change", change_confidence)  # erst beim Loslassen, nicht bei jedem Zwischenwert
        progress = ui.linear_progress(show_value=False).props("indeterminate").classes("w-[448px] invisible")
        status = ui.label().classes("text-caption h-4 -mt-2")  # feste Höhe, damit nichts springt
        image = ui.image().props("fit=contain").classes("w-[448px] h-[448px] bg-grey-2")  # fester Rahmen, Hoch- und Querformat gleich groß
        with image:
            placeholder = ui.label("Bild hochladen oder Foto aufnehmen").classes("absolute-full flex flex-center text-center text-grey-6 bg-transparent")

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
        reset_button = ui.button("Neu zählen", icon="refresh", on_click=reset)

show_counts([])
show_image()
detect(Image.new("RGB", (640, 640)))  # Modell vorwärmen, damit das erste Foto nicht 3 Sekunden länger braucht

certs = Path(__file__).parent.parent / "certs"  # mit Zertifikat läuft die App über HTTPS (nötig für die Kamera am Handy)
https = {"ssl_certfile": certs / "cert.pem", "ssl_keyfile": certs / "key.pem"} if (certs / "cert.pem").exists() else {}

ui.run(title="Money Recognition Tool", **https)
