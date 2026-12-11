// Falling binary (0/1) rain drawn on a fixed background canvas.
(function () {
  const canvas = document.getElementById("binary-rain");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const FONT_SIZE = 16;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let drops = [];

  function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const columns = Math.ceil(canvas.width / FONT_SIZE);
    drops = Array.from({ length: columns }, () => Math.floor(Math.random() * -canvas.height / FONT_SIZE));
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }

  function draw() {
    // Translucent black wash leaves fading trails behind each falling digit.
    ctx.fillStyle = "rgba(0, 0, 0, 0.08)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.font = FONT_SIZE + "px 'JetBrains Mono', Consolas, monospace";

    for (let i = 0; i < drops.length; i++) {
      const y = drops[i] * FONT_SIZE;
      if (y >= 0) {
        // Leading digit is bright, the trail fades to dim green.
        ctx.fillStyle = Math.random() > 0.97 ? "#ccffcc" : "rgba(0, 255, 0, 0.55)";
        ctx.fillText(Math.random() > 0.5 ? "1" : "0", i * FONT_SIZE, y);
      }
      if (y > canvas.height && Math.random() > 0.975) drops[i] = 0;
      drops[i]++;
    }
  }

  resize();
  window.addEventListener("resize", resize);
  if (reduceMotion) {
    for (let k = 0; k < 120; k++) draw(); // one static frame
    return;
  }
  setInterval(draw, 50);
})();
