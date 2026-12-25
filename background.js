(typeof browser !== "undefined" ? browser : chrome).runtime.onMessage.addListener((message) => {
  if (!message || message.type !== "TRACK_UPDATE") return;

  fetch("http://127.0.0.1:8765/update", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(message.track || {})
  }).catch((error) => {
    console.warn("Не удалось связаться с локальной программой:", error);
  });
});