import base64
import io

from nicegui import run, ui
from PIL import Image, ImageOps

from detector import detect

NOTES = [5, 10, 20, 50, 100, 200, 500]

count_labels = {}
photos = {"original": "", "boxed": ""}


def show_counts(detections):
    total = 0
    for note in NOTES:
        count = detections.count(f"{note}eur")
        count_labels[note].set_text(f"{count} ×")
        total += note * count
    total_label.set_text(f"Gesamtsumme: {total:.2f} €".replace(".", ","))


def show_image():
    image.set_source(photos["boxed"] if box_switch.value else photos["original"])


async def handle_upload(e):
    data = await e.file.read()
    upload.reset()  # Warteschlange leeren, damit sofort das nächste Bild gewählt werden kann
    original = "data:image/jpeg;base64," + base64.b64encode(data).decode()
    photos.update(original=original, boxed=original)  # sofort anzeigen, Rahmen folgen
    show_image()
    photo = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    detections, boxed = await run.io_bound(detect, photo)
    photos["boxed"] = boxed
    show_image()
    show_counts(detections)


def reset():
    photos.update(original="", boxed="")
    show_image()
    upload.reset()
    show_counts([])


ui.label("Money Recognition Tool").classes("text-h5")

with ui.row().classes("w-full no-wrap"):

    with ui.column().classes("w-1/2"):
        upload = ui.upload(auto_upload=True, on_upload=handle_upload).props('accept="image/*"').classes("hidden")
        ui.button("Bild hochladen", icon="upload").on(
            "click", js_handler=f"() => document.getElementById('{upload.html_id}').querySelector('input').click()")
        box_switch = ui.switch("Rahmen anzeigen", on_change=show_image)
        image = ui.image().props("fit=contain").classes("w-[448px] h-[448px] bg-grey-2")  # fester Rahmen, Hoch- und Querformat gleich groß

    with ui.column().classes("w-1/2"):
        with ui.grid(columns=4):
            for note in NOTES:
                with ui.card():
                    ui.label(f"{note} €").classes("text-bold")
                    count_labels[note] = ui.label("0 ×")
        total_label = ui.label("Gesamtsumme: 0,00 €").classes("text-h6")
        ui.button("Neu zählen", icon="refresh", on_click=reset)

ui.run(title="Money Recognition Tool")
