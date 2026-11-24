import base64

from nicegui import ui

NOTES = [5, 10, 20, 50, 100, 200, 500]

# Platzhalter, bis das Modell fertig ist: Folgende Scheine wurden erkannt
DEMO_DETECTIONS = ["50eur", "50eur", "20eur", "5eur"]

count_labels = {}


def show_counts(detections):
    total = 0
    for note in NOTES:
        count = detections.count(f"{note}eur")
        count_labels[note].set_text(f"{count} ×")
        total += note * count
    total_label.set_text(f"Gesamtsumme: {total:.2f} €".replace(".", ","))


async def handle_upload(e):
    data = await e.file.read()
    image.set_source("data:image/jpeg;base64," + base64.b64encode(data).decode())
    show_counts(DEMO_DETECTIONS)


def reset():
    image.set_source("")
    upload.reset()
    show_counts([])


ui.label("Money Recognition Tool").classes("text-h5")

with ui.row().classes("w-full no-wrap"):

    with ui.column().classes("w-1/2"):
        upload = ui.upload(label="Bild hochladen", auto_upload=True, on_upload=handle_upload).classes("w-full")
        image = ui.image().classes("w-full")

    with ui.column().classes("w-1/2"):
        with ui.grid(columns=4):
            for note in NOTES:
                with ui.card():
                    ui.label(f"{note} €").classes("text-bold")
                    count_labels[note] = ui.label("0 ×")
        total_label = ui.label("Gesamtsumme: 0,00 €").classes("text-h6")
        ui.button("Neu zählen", icon="refresh", on_click=reset)

ui.run(title="Money Recognition Tool")
