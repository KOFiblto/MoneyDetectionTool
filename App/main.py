import base64

from nicegui import ui


async def handle_upload(e):
    data = await e.file.read()
    image.set_source("data:image/jpeg;base64," + base64.b64encode(data).decode())


ui.label("Money Recognition Tool").classes("text-h5")

with ui.row():

    with ui.column():
        ui.upload(label="Bild hochladen", auto_upload=True, on_upload=handle_upload)
        image = ui.image().classes("w-96")


    with ui.column():
        for note in [5, 10, 20, 50, 100, 200, 500]:
            ui.label(f"{note} €: 0 ×")
        ui.label("Gesamtsumme: 0,00 €").classes("text-h6")

ui.run(title="Money Recognition Tool")
