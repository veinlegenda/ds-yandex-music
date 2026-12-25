(() => {
  const script = document.createElement("script");
  script.src = (typeof browser !== "undefined" ? browser.runtime.getURL("page.js") : chrome.runtime.getURL("page.js"));
  script.onload = () => script.remove();
  (document.documentElement || document.head).appendChild(script);

  window.addEventListener("message", (event) => {
    if (event.source !== window) return;
    if (!event.data || event.data.source !== "ym-discord-presence") return;

    const api = typeof browser !== "undefined" ? browser : chrome;
    api.runtime.sendMessage({
      type: "TRACK_UPDATE",
      track: event.data.track
    });
  });
})();