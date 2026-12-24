/* Progressive enhancement: keep native controls as the no-JS fallback. */
(() => {
  "use strict";
  for (const frame of document.querySelectorAll(".fx-video-frame")) {
    const video = frame.querySelector("video");
    const button = frame.querySelector(".fx-video-play");
    if (!video || !button) continue;
    const show = () => { button.hidden = !video.paused; };
    video.addEventListener("play", () => { button.hidden = true; video.controls = true; });
    video.addEventListener("pause", show);
    video.addEventListener("ended", show);
    video.addEventListener("error", () => { video.controls = true; show(); });
    button.addEventListener("click", () => {
      video.controls = true;
      // No autoplay, external request or hidden tracking beyond normal playback.
      try {
        const playing = video.play();
        if (playing && playing.catch) playing.catch(show);
      } catch (_) { show(); }
    });
    if (video.paused && !video.error) video.controls = false;
    show();
  }
})();
