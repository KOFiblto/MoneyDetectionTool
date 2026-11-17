import base64

from nicegui import ui


async def handle_upload(e):
    data = await e.file.read()
    image.set_source("data:image/jpeg;base64," + base64.b64encode(data).decode())


ui.label("Money Recognition Tool").classes("text-h5")

with ui.row().classes("w-full no-wrap"):

    with ui.column().classes("w-1/2"):
        ui.upload(label="Bild hochladen", auto_upload=True, on_upload=handle_upload).classes("w-full")
        image = ui.image().classes("w-full")

    with ui.column().classes("w-1/2"):
        with ui.grid(columns=4):
            for note in [5, 10, 20, 50, 100, 200, 500]:
                with ui.card():
                    ui.label(f"{note} €").classes("text-bold")
                    ui.label("0 ×")
        ui.label("Gesamtsumme: 0,00 €").classes("text-h6")

ui.run(title="Money Recognition Tool")
