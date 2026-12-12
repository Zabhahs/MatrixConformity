// embed.js -- mount the soul renderer on any canvas.
//
//   import { mountSoul } from ".../modules/visualizer/renderer/embed.js";
//   const soul = await mountSoul(canvas, "scene.json" | sceneObject, {
//     emergence, paused, shaderBase,
//     observer: { lat, lon },            // the viewer's place; overrides scene.sky.observer
//     clock: () => new Date(),           // the moment shown (default: now); pins the hour in tests
//     fit: "cover",                      // fill the canvas, cropping the frame (default: integer-scale letterbox)
//     view: "dome" | "full",             // the first view (default: style.armillary.view)
//     maxFps: 30,                        // cap the frame rate (default: the display's)
//     reducedMotion: true,               // default: the page's prefers-reduced-motion; true mounts on a still frame
//     visible: false,                    // hold the loop off until soul.setVisible(true)
//     onContextLost() {}, onContextRestored(soul, error) {}   // the WebGL context was lost / is back (rebuilt)
//   });
//   soul.setEmergence(2.4);   // any point of the emergence scale; null returns to the scene's own
//   soul.setObserver({ lat: 47.6, lon: -122.3 });
//   soul.timeOfDay();         // { sunAltitude, day, golden, night }: the real Sun and the palette weights
//   soul.regionAt(ev.clientX, ev.clientY);   // 'form' | 'metal' | 'familiar' | 'sky' | 'armillary' | 'moon' | 'earth' | 'base' | null
//   soul.setView("full");     // ease out (style.armillary.full_view_seconds) to the whole globe; "dome" eases back
//   soul.view();              // "dome" | "full"
//   soul.skyBodies();         // { moon: {altitude, azimuth, illumination, waxing, visible, ...},
//                             //   eye_moon: {altitude, azimuth, dir, radius_deg, visible, illumination,
//                             //   anchor: "moon" | "fixed" (style.sky_bodies.eye_moon_anchor)} }
//   soul.setBodySurface("moon", painter);   // swap a sky body's surface (painter name, function or {width, height, data}):
//                                           // a sphere map, or with layout "face" (painter.layout / the object's
//                                           // layout) a square map of the face as seen, the disc touching its edges
//   soul.setScene(otherScene);
//   soul.setVisible(false);   // the host hides the canvas: stop drawing (it also stops off-screen and in a hidden tab)
//   soul.redraw();            // after a lost context: try to rebuild now; resolves true when drawing again
//   soul.contextLost;         // true while the WebGL context is gone
//   soul.dispose();
//
// The hour is real: the Sun's altitude and azimuth (NOAA solar position) for the observer and
// opts.clock(), recomputed every 30 s, blend the day, golden-hour and night palettes of
// style.time_of_day. Without opts.observer or scene.sky.observer the longitude comes from the
// device's UTC offset at latitude 45.
//
// The armillary (scene.armillary, the subject's chart sphere) is the dome of the firmament: centred
// on the soul at style.armillary.dome_radius, turning at the sidereal rate, red by day and gold at
// night. The real Moon (a low-precision lunar ephemeris) and the Mystic Moon's Earth hang in the sky.
//
// The prototype reaches it through window.Soul.embedRenderer (ui/prototype/js/soul.js).

import { createRenderer, fetchScene, run, stageName, STAGES } from "./renderer.js";

export { STAGES, stageName };

export async function mountSoul(canvas, sceneOrUrl, opts = {}) {
  const scene = typeof sceneOrUrl === "string" ? await fetchScene(sceneOrUrl) : sceneOrUrl;
  let renderer = await createRenderer(canvas, { ...opts, scene });
  if (opts.emergence !== undefined) renderer.emergence = opts.emergence;
  let api = null;
  const loseExt = renderer.gl.getExtension("WEBGL_lose_context");   // kept: a lost context cannot be asked for it
  // a restored context has lost every buffer, texture and program: a new renderer on the same canvas
  // takes over the old one's scene, emergence, observer, view and body surfaces
  const rebuild = async (old) => {
    const next = await createRenderer(canvas, { ...opts, scene: old.scene, view: old.view() });
    next.emergence = old.emergence;
    next.playing = old.playing;
    if (old.observerOverride) next.setObserver(old.observerOverride);
    for (const [body, surface] of Object.entries(old.surfaceOverride || {})) next.setBodySurface(body, surface);
    next.setView(old.view(), true);
    renderer = next;
    return next;
  };
  const loop = run(renderer, {
    ...opts, rebuild,
    onContextLost() { if (opts.onContextLost) opts.onContextLost(api); },
    onContextRestored(r, err) { if (opts.onContextRestored) opts.onContextRestored(api, err); },
  });
  const poke = (n) => loop.poke(n);
  api = {
    get renderer() { return renderer; },
    scene: () => renderer.scene,
    setScene(s) { renderer.setScene(s); poke(); },
    async loadScene(url) { renderer.setScene(await fetchScene(url)); poke(); },
    setEmergence(e) { renderer.emergence = e === null || e === undefined ? null : e; poke(); },
    emergence() { return renderer.emergence ?? (renderer.scene && renderer.scene.clarity ? renderer.scene.clarity.emergence : 0); },
    stage() { return stageName(this.emergence()); },
    setObserver(o) { renderer.setObserver(o); poke(); },
    timeOfDay() { return renderer.timeOfDay(); },
    regionAt(clientX, clientY) { return renderer.regionAt(clientX, clientY); },
    setView(v, immediate) { renderer.setView(v, !!immediate); poke(immediate ? 0 : 400); },
    view() { return renderer.view(); },
    skyBodies() { return renderer.skyBodies(); },
    setBodySurface(body, surface) { renderer.setBodySurface(body, surface); poke(); },
    play() { renderer.playing = true; loop.poke(); },
    pause() { renderer.playing = false; poke(); },
    get playing() { return renderer.playing; },
    get time() { return loop.time; },
    set time(v) { loop.time = v; poke(); },
    get reducedMotion() { return loop.reducedMotion; },
    get drawing() { return loop.drawing; },
    get contextLost() { return loop.lost; },
    setVisible(b) { loop.setVisible(b); },
    async redraw() {
      if (!loop.lost) { poke(); return true; }
      if (renderer.gl.isContextLost()) {
        // only a context lost on request (WEBGL_lose_context) can be asked back; a browser-lost one returns by itself
        try { if (loseExt) loseExt.restoreContext(); } catch (e) { /* not available */ }
        await new Promise((ok) => setTimeout(ok, 300));
        if (renderer.gl.isContextLost()) return false;
      }
      await loop.maybeRestore();
      return !loop.lost;
    },
    dispose() { loop.stop(); },
  };
  return api;
}
