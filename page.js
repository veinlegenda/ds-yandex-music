(() => {
  if (window.__ymDiscordPresenceStarted) return;
  window.__ymDiscordPresenceStarted = true;

  function findAudio() {
    const audios = Array.from(document.querySelectorAll("audio"));
    return audios.find(a => !a.paused && !a.ended) ||
           audios.find(a => a.readyState > 0) ||
           audios[0] ||
           null;
  }

  function sendTrack() {
    const audio = findAudio();
    const meta = navigator.mediaSession && navigator.mediaSession.metadata;

    let title = meta && meta.title ? meta.title.trim() : "";
    let artist = meta && meta.artist ? meta.artist.trim() : "";
    let album = meta && meta.album ? meta.album.trim() : "";
    let artwork = "";

    if (meta && meta.artwork && meta.artwork.length) {
      const best = meta.artwork.find(x => x.sizes && x.sizes.includes("512x512")) ||
                   meta.artwork[meta.artwork.length - 1];
      artwork = best && best.src ? best.src : "";
    }

    if (!title) {
      const docTitle = (document.title || "").replace(/\s*[—|]\s*Яндекс Музыка.*$/i, "").trim();
      title = docTitle;
    }

    if (!title || /Яндекс Музыка/i.test(title)) {
      if (!audio || audio.paused) {
        window.postMessage({
          source: "ym-discord-presence",
          track: { playing: false }
        }, "*");
        return;
      }
    }

    const playbackState = navigator.mediaSession
      ? navigator.mediaSession.playbackState
      : "none";
    const playing = audio ? (!audio.paused && !audio.ended) :
      (playbackState === "playing");
    const paused = !playing && Boolean(title) &&
      (playbackState === "paused" || Boolean(audio && audio.paused && audio.currentTime > 0));

    const currentTime = audio && Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
    const duration = audio && Number.isFinite(audio.duration) ? audio.duration : 0;

    window.postMessage({
      source: "ym-discord-presence",
      track: {
        title: title || "Неизвестный трек",
        artist: artist || "Яндекс Музыка",
        album,
        artwork,
        playing: Boolean(playing),
        paused: Boolean(paused),
        currentTime,
        duration,
        pageTitle: document.title || ""
      }
    }, "*");
  }

  sendTrack();
  setInterval(sendTrack, 1500);

  document.addEventListener("play", sendTrack, true);
  document.addEventListener("pause", sendTrack, true);
  document.addEventListener("ended", sendTrack, true);
})();