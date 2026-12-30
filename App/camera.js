// Kamera im Browser: zeigt das Livebild im Fenster, "take" schickt ein Foto an Python (Event "photo")
window.camera = {
  stream: null,
  request: 0,  // zählt bei jedem "stop" hoch, damit ein abgebrochener Start nichts mehr tut

  // Rückgabe: "" (Kamerabild läuft), "cancelled" (Fenster wurde geschlossen) oder Name des Fehlers
  async start() {
    this.stop();
    const request = this.request;
    if (!navigator.mediaDevices) return "NoHTTPS";  // ohne HTTPS gibt der Browser die Kamera nicht frei
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1920 } } });
      if (request !== this.request) {  // während der Erlaubnis-Frage abgebrochen
        stream.getTracks().forEach((track) => track.stop());
        return "cancelled";
      }
      this.stream = stream;
      let video = null;
      for (let i = 0; i < 40 && !(video = document.getElementById("camera-video")); i++) {
        await new Promise((resolve) => setTimeout(resolve, 50));  // warten, bis das Fenster offen ist
      }
      video.srcObject = this.stream;
      await video.play();
      return request === this.request ? "" : "cancelled";
    } catch (error) {
      if (request !== this.request) return "cancelled";
      this.stop();
      return error.name;
    }
  },

  take() {
    const video = document.getElementById("camera-video");
    if (!video.videoWidth) return;  // noch kein Kamerabild
    const canvas = document.createElement("canvas");
    const scale = Math.min(1, 1280 / Math.max(video.videoWidth, video.videoHeight));  // höchstens 1280 Pixel, sonst ist die Nachricht zu lang
    canvas.width = Math.round(video.videoWidth * scale);
    canvas.height = Math.round(video.videoHeight * scale);
    const context = canvas.getContext("2d");
    context.imageSmoothingQuality = "high";
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    let quality = 0.9;
    let photo = canvas.toDataURL("image/jpeg", quality);
    while (photo.length > 800000 && quality > 0.3) {  // Grenze der Verbindung: 1 MB pro Nachricht
      quality -= 0.15;
      photo = canvas.toDataURL("image/jpeg", quality);
    }
    emitEvent("photo", photo);
  },

  stop() {
    this.request++;
    if (this.stream) this.stream.getTracks().forEach((track) => track.stop());
    this.stream = null;
  },
};
