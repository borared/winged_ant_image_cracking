// Two winged ants that fly across the screen at the same time, in opposite
// directions. The first wanders from a random edge, through a random point in
// the middle, out through another random edge. The second follows the same path
// mirrored through the centre of the screen, so it always flies the opposite way.
// Both rest off-screen for a few seconds, then cross again.
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  // Same ant as the logo, with each wing in its own group so it can flap.
  const SVG = `
<svg viewBox="0 0 100 100" aria-hidden="true">
  <g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <g class="wing wing-l">
      <path d="M46 36 C32 20 12 20 6 30 C10 41 30 42 46 40 Z" class="wing-skin"/>
      <path d="M45 37 L14 29" stroke-width=".8" opacity=".7"/>
      <path d="M46 42 C34 44 18 50 16 58 C26 61 39 53 46 45 Z" class="wing-skin"/>
    </g>
    <g class="wing wing-r">
      <path d="M54 36 C68 20 88 20 94 30 C90 41 70 42 54 40 Z" class="wing-skin"/>
      <path d="M55 37 L86 29" stroke-width=".8" opacity=".7"/>
      <path d="M54 42 C66 44 82 50 84 58 C74 61 61 53 54 45 Z" class="wing-skin"/>
    </g>
    <g class="legs">
      <path d="M47 19 L42 10 L33 7 M53 19 L58 10 L67 7"/>
      <path d="M45 39 L33 43 L26 50 M55 39 L67 43 L74 50"/>
      <path d="M45 43 L34 54 L30 66 M55 43 L66 54 L70 66"/>
      <path d="M46 47 L39 62 L37 80 M54 47 L61 62 L63 80"/>
    </g>
    <g class="body" fill="#000">
      <circle cx="50" cy="24" r="6.5"/>
      <ellipse cx="50" cy="40" rx="5.5" ry="9"/>
      <circle cx="50" cy="52.5" r="2.5"/>
      <ellipse cx="50" cy="71" rx="10" ry="15"/>
    </g>
    <path d="M41 66 Q50 69 59 66 M40.5 74 Q50 77 59.5 74" stroke-width=".8" opacity=".7"/>
    <circle cx="46.5" cy="22" r="1.6" fill="currentColor"/><circle cx="53.5" cy="22" r="1.6" fill="currentColor"/>
  </g>
</svg>`;

  const makeAnt = () => {
    const el = document.createElement("div");
    el.className = "flying-ant";
    el.innerHTML = SVG;
    el.style.opacity = "0";
    document.body.appendChild(el);
    return el;
  };
  const ants = [makeAnt(), makeAnt()];

  const rand = (a, b) => a + Math.random() * (b - a);
  const size = () => ants[0].offsetWidth || 240;

  // Flight state of the first ant; the second is its mirror image.
  let x, y, heading, route, speed, t, phase1, phase2, flying = false, last = 0;

  /** A point just outside a random edge (0 top, 1 right, 2 bottom, 3 left). */
  function edgePoint(edge) {
    const m = size(), W = innerWidth, H = innerHeight;
    if (edge === 0) return { x: rand(0, W), y: -m };
    if (edge === 1) return { x: W + m, y: rand(0, H) };
    if (edge === 2) return { x: rand(0, W), y: H + m };
    return { x: -m, y: rand(0, H) };
  }

  function launch() {
    const edge = Math.floor(Math.random() * 4);
    const start = edgePoint(edge);
    // Pass through a random point in the middle of the screen, then exit through
    // any other random edge, so each crossing takes a new direction.
    const mid = { x: rand(0.2, 0.8) * innerWidth, y: rand(0.2, 0.8) * innerHeight };
    route = [mid, edgePoint((edge + 1 + Math.floor(Math.random() * 3)) % 4)];
    x = start.x; y = start.y;
    heading = Math.atan2(mid.y - y, mid.x - x);
    speed = rand(95, 150);            // px per second: slow and dramatic
    t = 0;
    phase1 = rand(0, 6.28); phase2 = rand(0, 6.28);
    flying = true;
    ants.forEach((a) => { a.style.opacity = "1"; });
  }

  function land() {
    flying = false;
    ants.forEach((a) => { a.style.opacity = "0"; });
    setTimeout(launch, rand(2500, 7000)); // rest off-screen, then fly again
  }

  /** Place an ant centred on (px, py), its head (up in the SVG) facing angle `dir`. */
  function place(el, px, py, dir) {
    const s = size();
    el.style.transform = `translate(${px - s / 2}px, ${py - s / 2}px) rotate(${dir + Math.PI / 2}rad)`;
  }

  function step(now) {
    const dt = Math.min((now - (last || now)) / 1000, 0.05);
    last = now;
    if (flying) {
      t += dt;
      // Head roughly toward the next point, swerving on two mixed sine waves so the path looks random.
      const target = route[0];
      const toTarget = Math.atan2(target.y - y, target.x - x);
      // Slower swerves and gentler turns to match the slow flight, so the curves stay wide and smooth.
      const wobble = 0.9 * Math.sin(t * 0.75 + phase1) + 0.5 * Math.sin(t * 1.8 + phase2);
      let diff = toTarget + wobble - heading;
      diff = Math.atan2(Math.sin(diff), Math.cos(diff)); // shortest turn
      heading += diff * Math.min(1, dt * 1.5);

      x += Math.cos(heading) * speed * dt;
      y += Math.sin(heading) * speed * dt;

      place(ants[0], x, y, heading);
      // Mirror through the screen centre: opposite position, opposite direction.
      place(ants[1], innerWidth - x, innerHeight - y, heading + Math.PI);

      const s = size();
      const reached = Math.hypot(target.x - x, target.y - y) < s * 0.6;
      if (reached) route.shift();
      const offScreen = x < -s || y < -s || x > innerWidth + s || y > innerHeight + s;
      if (!route.length || (route.length === 1 && offScreen) || t > 60) land();
    }
    requestAnimationFrame(step);
  }

  setTimeout(launch, 1200);
  requestAnimationFrame(step);
})();
