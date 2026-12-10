// embed.js -- mount the soul renderer on any canvas.
//
//   import { mountSoul } from ".../modules/visualizer/renderer/embed.js";
//   const soul = await mountSoul(canvas, "scene.json" | sceneObject, {
//     emergence, paused, shaderBase,
//     observer: { lat, lon },            // the viewer's place; overrides scene.sky.observer
//     clock: () => new Date(),           // the moment shown (default: now); pins the hour in tests
//     fit: "cover",                      // fill the canvas, cropping the frame (default: integer-scale letterbox)
//   });
//   soul.setEmergence(2.4);   // any point of the emergence scale; null returns to the scene's own
//   soul.setObserver({ lat: 47.6, lon: -122.3 });
//   soul.timeOfDay();         // { sunAltitude, day, golden, night }: the real Sun and the palette weights
//   soul.regionAt(ev.clientX, ev.clientY);   // 'form' | 'metal' | 'familiar' | 'sky' | 'armillary' | 'base' | null
//   soul.setScene(otherScene);
//   soul.dispose();
//
// The hour is real: the Sun's altitude and azimuth (NOAA solar position) for the observer and
// opts.clock(), recomputed every 30 s, blend the day, golden-hour and night palettes of
// style.time_of_day. Without opts.observer or scene.sky.observer the longitude comes from the
// device's UTC offset at latitude 45.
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
    play() { renderer.playing = true; },
    pause() { renderer.playing = false; },
    get playing() { return renderer.playing; },
    get time() { return loop.time; },
    set time(v) { loop.time = v; },
    dispose() { loop.stop(); },
  };
}
