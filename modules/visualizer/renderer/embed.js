// embed.js -- mount the soul renderer on any canvas.
//
//   import { mountSoul } from ".../modules/visualizer/renderer/embed.js";
//   const soul = await mountSoul(canvas, "scene.json" | sceneObject, {
//     emergence, paused, shaderBase,
//     observer: { lat, lon },            // the viewer's place; overrides scene.sky.observer
//     clock: () => new Date(),           // the moment shown (default: now); pins the hour in tests
//     fit: "cover",                      // fill the canvas, cropping the frame (default: integer-scale letterbox)
//     view: "dome" | "full",             // the first view (default: style.armillary.view)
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
  const renderer = await createRenderer(canvas, { ...opts, scene });
  if (opts.emergence !== undefined) renderer.emergence = opts.emergence;
  const loop = run(renderer, opts);
  return {
    renderer,
    scene: () => renderer.scene,
    setScene(s) { renderer.setScene(s); },
    async loadScene(url) { renderer.setScene(await fetchScene(url)); },
    setEmergence(e) { renderer.emergence = e === null || e === undefined ? null : e; },
    emergence() { return renderer.emergence ?? (renderer.scene && renderer.scene.clarity ? renderer.scene.clarity.emergence : 0); },
    stage() { return stageName(this.emergence()); },
    setObserver(o) { renderer.setObserver(o); },
    timeOfDay() { return renderer.timeOfDay(); },
    regionAt(clientX, clientY) { return renderer.regionAt(clientX, clientY); },
    setView(v, immediate) { renderer.setView(v, !!immediate); },
    view() { return renderer.view(); },
    skyBodies() { return renderer.skyBodies(); },
    setBodySurface(body, surface) { renderer.setBodySurface(body, surface); },
    play() { renderer.playing = true; },
    pause() { renderer.playing = false; },
    get playing() { return renderer.playing; },
    get time() { return loop.time; },
    set time(v) { loop.time = v; },
    dispose() { loop.stop(); },
  };
}
