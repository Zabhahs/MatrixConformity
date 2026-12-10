// embed.js -- mount the soul renderer on any canvas.
//
//   import { mountSoul } from ".../modules/visualizer/renderer/embed.js";
//   const soul = await mountSoul(canvas, "scene.json" | sceneObject, { emergence, paused, shaderBase });
//   soul.setEmergence(2.4);   // any point of the emergence scale; null returns to the scene's own
//   soul.setScene(otherScene);
//   soul.dispose();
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
    play() { renderer.playing = true; },
    pause() { renderer.playing = false; },
    get playing() { return renderer.playing; },
    get time() { return loop.time; },
    set time(v) { loop.time = v; },
    dispose() { loop.stop(); },
  };
}
