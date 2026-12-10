#version 300 es
// ps1_vertex.glsl -- vertex stage of the soul's body for the "Texture of the Soul" visualizer.
// GLSL ES 3.00 (WebGL2). Design: docs/visualizer/style.md section 2. Parameters: maps/style.json.
//
// What this stage does, in order:
//   0. Struggle deformations (style.md section 5): membrane rounding and push-through bulges,
//      melt (sag, spread, drip strands), shake-off scatter of faces and a jitter burst, and the
//      high-clarity waver. Driven by the clarity.* struggle cycle and motion.*.
//   1. Object-space fixed-point quantisation (style.obj_quant): positions lose precision the way
//      a 16-bit fixed-point transform engine loses it; close to camera the surface swims.
//   2. Standard transform to clip space.
//   3. Screen-grid snapping (style.snap_px): the projected vertex is rounded to a grid of
//      style.snap_px pixels of the low internal framebuffer (style.internal_res). No sub-pixel
//      precision survives, so edges crawl and vertices jump a whole cell at a time.
//   4. Per-vertex lighting (Gouraud): key, rim and accent lights from sky.light.*, ambient from
//      the void, plus the figure's own light (style.selflight). The vertex colour is quantised to
//      style.light_steps levels before interpolation.
//   5. Per-vertex Fresnel term and depth fog (style.fog_near / style.fog_far), also Gouraud.
//   6. Affine interpolation: GLSL ES 3.00 has no `noperspective`, so every screen-linear varying
//      is sent multiplied by clip.w together with clip.w itself; the fragment stage divides one by
//      the other and gets screen-space-linear (perspective-incorrect) values. style.affine mixes
//      between that and the perspective-correct value.
//
// Inputs from other namespaces arrive as uniforms (names in comments). Mesh comes from form.*.

precision highp float;

// ---- attributes (from the form layer's mesh)
layout(location = 0) in vec3 a_position;   // object space, soul radius = 1
layout(location = 1) in vec3 a_normal;
layout(location = 2) in vec2 a_uv;
layout(location = 3) in vec4 a_tangent;    // xyz tangent, w handedness (for metal.* grain)
layout(location = 4) in float a_edge;      // 0 flat .. 1 crease or silhouette (baked by form.*)
layout(location = 5) in vec3 a_faceCentre; // centroid of this vertex's triangle (un-indexed mesh)

// ---- transforms
uniform mat4 u_model;
uniform mat4 u_view;
uniform mat4 u_proj;
uniform vec3 u_cameraPos;                  // world space

// ---- style.* (PS1 layer)
uniform vec2  u_internalRes;               // style.internal_res, e.g. (320, 240)
uniform float u_snapPx;                    // style.snap_px, grid cell in internal pixels (>= 1)
uniform float u_objQuant;                  // style.obj_quant, steps per soul radius (0 = off)
uniform float u_lightSteps;                // style.light_steps, Gouraud quantisation levels (0 = off)
uniform float u_fogNear;                   // style.fog_near, view-space distance (soul radii)
uniform float u_fogFar;                    // style.fog_far
uniform float u_selfLight;                 // style.selflight, emission of the figure 0..2
uniform vec3  u_selfColour;                // style.halo_colour (linear)

// ---- lights (sky.light.* from the skybox layer)
uniform vec3  u_keyDir;                    // sky.light.key.dir (toward the light, world)
uniform vec3  u_keyColour;                 // sky.light.key.colour * sky.light.key.intensity
uniform vec3  u_rimColour;                 // sky.light.rim.colour * sky.light.rim.intensity
uniform vec3  u_accentDir;                 // sky.light.accent.dir
uniform vec3  u_accentColour;              // sky.light.accent.colour * sky.light.accent.intensity
uniform vec3  u_ambient;                   // style.void_colour * style.void_ambient

// ---- motion.* displacement (applied by the form/motion layer; optional extra here)
uniform float u_time;
uniform float u_tremorAmp;                 // motion.tremor_amp (fraction of radius)
uniform float u_tremorHz;                  // motion.tremor_hz

// ---- struggle (style.md section 5)
uniform float u_membraneRound;             // style.membrane_round: 0 own shape .. 1 pulled to a sphere
uniform float u_membraneInflate;           // style.membrane_inflate: offset of the membrane shell
uniform vec4  u_push[4];                   // xyz push direction (object), w strength (radii)
uniform float u_pushWidth;                 // style.push_width: angular radius of a bulge (radians)
uniform float u_melt;                      // style.melt 0..1 (envelope from the clarity cycle)
uniform float u_sagDepth;                  // style.melt_sag: downward travel at full melt (radii)
uniform float u_spread;                    // style.melt_spread: widening of the lower body
uniform float u_dripDensity;               // style.drip_density: share of vertices that drip
uniform float u_dripLen;                   // style.drip_len: extra drop of a drip strand (radii)
uniform float u_scatter;                   // style.shake_scatter: face fly-out distance (radii)
uniform float u_jitterBurst;               // style.shake_jitter: per-vertex random offset (radii)
uniform float u_waver;                     // style.waver: slow lateral sway amplitude (radii)
uniform float u_floorY;                    // top of the plinth in object space: drips pool on it

// ---- screen-linear varyings: value * w, plus w
out vec2  v_uvW;          // uv * w (affine path)
out vec2  v_uvP;          // uv, perspective-correct path
out vec4  v_gouraudW;     // rgb lit colour * w, a = fresnel * w
out float v_fogW;         // fog factor * w
out float v_w;            // clip.w
// ---- perspective-correct varyings for the per-fragment metal sheen
out vec3  v_posW;         // world position
out vec3  v_posObj;       // object position (metal cell field)
out vec3  v_normalW;      // world normal
out vec4  v_tangentW;     // world tangent, handedness
out float v_edge;
out float v_stretch;      // membrane stretch from push-through, 0 rest .. 1 thinnest
out float v_melt;         // local melt amount, for the dithered dissolve

float quantise(float x, float steps) {
    return steps > 0.5 ? floor(x * steps + 0.5) / steps : x;
}

vec3 quantise3(vec3 x, float steps) {
    return steps > 0.5 ? floor(x * steps + 0.5) / steps : x;
}

// Cheap per-vertex hash for the tremor phase.
float hash13(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

void main() {
    vec3 p = a_position;
    vec3 n = a_normal;

    // 0a. membrane: pull toward a sphere and inflate along the normal
    float r = length(p);
    vec3 dirP = r > 1e-5 ? p / r : n;
    p = mix(p, dirP * max(r, 1.0), u_membraneRound) + n * u_membraneInflate;

    // 0b. push-through: the inner figure presses the membrane outward at up to four sites
    float stretch = 0.0;
    for (int i = 0; i < 4; i++) {
        float w = u_push[i].w;
        if (w <= 0.0) continue;
        float ang = acos(clamp(dot(dirP, normalize(u_push[i].xyz)), -1.0, 1.0));
        float b = exp(-pow(ang / max(u_pushWidth, 1e-3), 2.0));
        p += dirP * w * b;
        stretch = max(stretch, b * clamp(w / 0.35, 0.0, 1.0));
    }

    // 0c. melt: sag (more at the bottom), spread at the base, drip strands on downward faces
    float low = smoothstep(1.0, -1.0, p.y);                  // 0 top .. 1 bottom
    float h = hash13(a_position * 7.31);
    p.y -= u_melt * u_sagDepth * (0.35 + 0.65 * low);
    p.xz *= 1.0 + u_melt * u_spread * low;
    float drip = step(h, u_dripDensity) * smoothstep(0.0, -0.6, n.y);
    p.y -= u_melt * u_dripLen * drip * (0.4 + 0.6 * hash13(a_position * 3.7));
    if (u_melt > 0.0) p.y = max(p.y, u_floorY + 0.01 * h);   // melt pools on the plinth (u_floorY = -1.2)
    float meltHere = u_melt * (0.4 + 0.6 * low) + drip * u_melt * 0.5;

    // 0d. shake-off: faces fly out along their centroid direction and regather; jitter burst
    vec3 fc = a_faceCentre;
    float fh = hash13(fc * 11.0 + 0.5);
    p += (length(fc) > 1e-5 ? normalize(fc) : n) * u_scatter * (0.3 + 0.7 * fh);
    float tick = floor(u_time * 24.0);
    p += (vec3(hash13(a_position + tick), hash13(a_position.yzx + tick), hash13(a_position.zxy + tick)) - 0.5)
         * 2.0 * u_jitterBurst;

    // 0e. waver: slow lateral sway that travels up the body
    p.x += u_waver * sin(p.y * 2.7 + u_time * 1.9);

    // 1. fixed-point object space
    if (u_objQuant > 0.5) {
        p = floor(p * u_objQuant + 0.5) / u_objQuant;
    }
    // optional tremor along the normal (motion.tremor_*), phase per vertex
    float ph = hash13(a_position * 17.0) * 6.2831853;
    p += n * u_tremorAmp * sin(u_time * u_tremorHz * 6.2831853 + ph);

    vec4 world = u_model * vec4(p, 1.0);
    vec3 nW = normalize(mat3(u_model) * a_normal);

    // 2. clip space
    vec4 clip = u_proj * u_view * world;

    // 3. snap to the coarse screen grid of the internal framebuffer
    if (clip.w > 0.0) {
        vec2 ndc = clip.xy / clip.w;
        vec2 px = (ndc * 0.5 + 0.5) * u_internalRes;          // internal pixels
        float g = max(u_snapPx, 1.0);
        px = floor(px / g + 0.5) * g;                         // round to grid, no sub-pixel
        ndc = px / u_internalRes * 2.0 - 1.0;
        clip.xy = ndc * clip.w;
    }
    gl_Position = clip;

    // 4. Gouraud lighting (per vertex)
    vec3 V = normalize(u_cameraPos - world.xyz);
    float ndl = max(dot(nW, normalize(u_keyDir)), 0.0);
    float nda = max(dot(nW, normalize(u_accentDir)), 0.0);
    float ndv = clamp(dot(nW, V), 0.0, 1.0);
    float rim = pow(1.0 - ndv, 2.0);                         // rim light comes from behind the soul
    vec3 lit = u_ambient
             + u_keyColour * ndl
             + u_accentColour * nda
             + u_rimColour * rim
             + u_selfColour * u_selfLight * (0.35 + 0.65 * ndv); // the figure lights itself, face first
    lit = quantise3(lit, u_lightSteps);

    // 5. Fresnel term (per vertex, so it facets with the mesh) and depth fog
    float fres = 1.0 - ndv;
    float dist = length(u_cameraPos - world.xyz);
    float fog = clamp((dist - u_fogNear) / max(u_fogFar - u_fogNear, 1e-3), 0.0, 1.0);

    // 6. affine varyings
    float w = clip.w;
    v_uvW = a_uv * w;
    v_uvP = a_uv;
    v_gouraudW = vec4(lit, fres) * w;
    v_fogW = fog * w;
    v_w = w;

    v_posW = world.xyz;
    v_posObj = p;
    v_normalW = nW;
    v_tangentW = vec4(normalize(mat3(u_model) * a_tangent.xyz), a_tangent.w);
    v_edge = a_edge;
    v_stretch = stretch;
    v_melt = clamp(meltHere, 0.0, 1.0);
}
