#version 300 es
// afterimage_pass.glsl -- frame-feedback afterimage and final composite, run once per frame on the
// low internal framebuffer. GLSL ES 3.00 (WebGL2). Fragment stage of a full-screen triangle.
// Design: docs/visualizer/style.md sections 4 and 6. Parameters: maps/style.json.
//
// Vertex stage to pair with (no attributes; draw 3 vertices):
//   #version 300 es
//   out vec2 v_uv;
//   void main() {
//       vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
//       v_uv = p;
//       gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
//   }
//
// Buffers (all at style.internal_res, RGBA8, NEAREST, CLAMP_TO_EDGE):
//   u_scene   sky and world after PASS_FOG (atmosphere_post.glsl): never trails
//   u_figure  the soul (body, halo, secondary geometry, ghost poses), premultiplied, alpha =
//             non-additive share (see hologram_fragment.glsl)
//   u_hidden  hidden traits drawn ONLY here (motion.ghosts below the present threshold): they feed
//             the afterimage and never reach the present frame directly
//   u_history previous afterimage of the soul (ping-pong)
//   u_figureF the familiar (familiar.* geometry drawn in the familiar register), premultiplied
//   u_historyF previous afterimage of the familiar (its own ping-pong)
// Outputs (MRT):
//   location 0 -> next soul history
//   location 1 -> next familiar history
//   location 2 -> composite, quantised to style.colour_bits, then blitted NEAREST to the canvas
//                 at an integer scale (gl.blitFramebuffer with gl.NEAREST)
//
// The two afterimages interact (style.md section 8): each history takes in the other's at
// style.trail_entangle (where the familiar has passed, the soul's trail lingers, and the reverse),
// and where both trails overlap they braid into interference fringes (style.trail_braid) in the
// mix of the two tints. The present figures never mix: only their afterimages touch.

precision highp float;

in vec2 v_uv;
layout(location = 0) out vec4 o_history;
layout(location = 1) out vec4 o_historyF;
layout(location = 2) out vec4 o_composite;

uniform sampler2D u_scene;
uniform sampler2D u_figure;
uniform sampler2D u_hidden;
uniform sampler2D u_history;
uniform sampler2D u_figureF;
uniform sampler2D u_historyF;

uniform vec2  u_res;            // style.internal_res
uniform float u_time;
uniform float u_dt;             // seconds since last frame

// ---- afterimage (style.trail_*)
uniform float u_decay;          // style.trail_decay: retention per 1/30 s (0..0.98)
uniform float u_floor;          // style.trail_floor: subtracted per frame so 8-bit trails clear
uniform vec2  u_drift;          // style.trail_drift: internal px per 1/30 s the trail slides
uniform float u_zoom;           // style.trail_zoom: scale per 1/30 s about the figure centre
uniform vec2  u_centre;         // figure centre in uv (from the form layer's bounding sphere)
uniform float u_break;          // style.trail_break 0..1: fragmentation of the trail
uniform float u_breakBlock;     // style.trail_break_block: block size in internal px
uniform float u_complement;     // style.trail_complement: 0 same hue .. 1 complementary hue
uniform float u_gain;           // style.trail_gain: brightness of the trail in the composite
uniform float u_feed;           // style.trail_feed: how much of the present figure enters history
uniform float u_hiddenGain;     // style.hidden_gain
uniform float u_hiddenComplement; // style.hidden_complement: hidden traits as negative afterimage
uniform float u_trailChromaPx;  // style.trail_chroma_px: R and B of the trail sampled apart

// ---- familiar trail and the interaction of the two afterimages
uniform float u_decayF;         // style.familiar_trail_decay
uniform vec2  u_driftF;         // style.familiar_trail_drift
uniform float u_gainF;          // style.familiar_trail_gain
uniform float u_entangle;       // style.trail_entangle 0..1
uniform float u_braid;          // style.trail_braid 0..1
uniform float u_braidPx;        // style.trail_braid_px: fringe spacing in internal px

// ---- grade (style.grade_*) and output quantisation
uniform vec3  u_lift;           // style.grade_lift
uniform vec3  u_gamma;          // style.grade_gamma
uniform vec3  u_gain3;          // style.grade_gain
uniform float u_saturation;     // style.grade_saturation
uniform float u_colourBits;     // style.colour_bits
uniform float u_dither;         // style.dither
uniform float u_blackout;       // camera cut: 1 for the cut frame(s), 0 otherwise
uniform int   u_postFollows;    // 1: atmosphere_post.glsl grades and dithers; write linear HDR here
uniform float u_figureExposure; // style.figure_exposure against the HDR world (0.6 day .. 1 night); 0 = unset = 1

const mat4 PS1_DITHER = mat4(
    -4.0,  2.0, -3.0,  3.0,
     0.0, -2.0,  1.0, -1.0,
    -3.0,  3.0, -4.0,  2.0,
     1.0, -1.0,  0.0, -2.0);

vec3 quantiseDither(vec3 c, float bits, float strength, vec2 fragCoord) {
    ivec2 i = ivec2(mod(floor(fragCoord), 4.0));
    float levels = exp2(bits);
    float step8 = 256.0 / levels;
    float d = PS1_DITHER[i.x][i.y] * (step8 / 8.0) * strength;
    vec3 q = floor(clamp(c * 255.0 + d, 0.0, 255.0) / step8);
    return q / (levels - 1.0);
}

float hash21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

// Rotate hue by 180 degrees while keeping the channel range: (max + min) - c.
vec3 complementOf(vec3 c) {
    float mx = max(c.r, max(c.g, c.b));
    float mn = min(c.r, min(c.g, c.b));
    return vec3(mx + mn) - c;
}

vec3 sampleHistory(sampler2D h, vec2 uv) {
    vec2 o = vec2(u_trailChromaPx / u_res.x, 0.0);
    return vec3(texture(h, uv + o).r,
                texture(h, uv).g,
                texture(h, uv - o).b);
}

void main() {
    float k = u_dt * 30.0;                                 // frames at 30 fps this step

    // ---- where this pixel's afterimage comes from: slid by drift, scaled about the centre
    vec2 uvH = v_uv - u_drift * k / u_res;
    uvH = u_centre + (uvH - u_centre) / pow(max(u_zoom, 1e-3), k);

    // ---- breaking: per block and per frame, a block is displaced or erased
    vec2 block = floor(v_uv * u_res / max(u_breakBlock, 1.0));
    float frameId = floor(u_time * 30.0);
    float h = hash21(block + frameId * 0.618);
    float erase = step(1.0 - 0.35 * u_break, h);           // up to 35% of blocks erased
    float shift = (hash21(block.yx + frameId) - 0.5) * u_break * 2.0 * u_breakBlock;
    uvH.x += step(1.0 - 0.6 * u_break, hash21(block * 1.37 + frameId)) * shift / u_res.x;

    vec3 hist = sampleHistory(u_history, uvH);
    float retain = pow(clamp(u_decay, 0.0, 0.999), k);
    hist = max(hist * retain - u_floor * k, 0.0) * (1.0 - erase);

    // familiar: its own drift and decay, unbroken (the companion's trail is the steadier one)
    vec2 uvF = v_uv - u_driftF * k / u_res;
    vec3 histF = sampleHistory(u_historyF, uvF);
    histF = max(histF * pow(clamp(u_decayF, 0.0, 0.999), k) - u_floor * k, 0.0);

    // ---- feeds
    vec4 fig = texture(u_figure, v_uv);
    vec4 hid = texture(u_hidden, v_uv);
    vec3 figFeed = mix(fig.rgb, complementOf(fig.rgb), u_complement) * u_feed;
    vec3 hidFeed = mix(hid.rgb, complementOf(hid.rgb), u_hiddenComplement) * u_hiddenGain;
    vec4 figF = texture(u_figureF, v_uv);
    vec3 nextHist = max(max(hist, histF * u_entangle), max(figFeed, hidFeed));
    vec3 nextHistF = max(max(histF, hist * u_entangle), figF.rgb * u_feed);
    o_history = vec4(nextHist, 1.0);
    o_historyF = vec4(nextHistF, 1.0);

    // braid: where both afterimages are present, interference fringes in the mix of the two
    float lS = dot(hist, vec3(0.333)), lF = dot(histF, vec3(0.333));
    float overlap = min(lS, lF);
    float fringe = 0.5 + 0.5 * cos(6.2831853 * (gl_FragCoord.x + gl_FragCoord.y) / max(u_braidPx, 1.0)
                                   + u_time * 2.0);
    vec3 braid = (hist + histF) * 0.5 * fringe * overlap * u_braid * 4.0;

    // ---- composite: scene under figure, plus the afterimage of earlier frames (not this one)
    vec3 scene = texture(u_scene, v_uv).rgb;
    float fx = u_figureExposure > 0.0 ? u_figureExposure : 1.0;
    vec3 c = scene * (1.0 - fig.a) * (1.0 - figF.a)
           + (fig.rgb + figF.rgb + hist * u_gain + histF * u_gainF + braid) * fx;

    if (u_postFollows == 1) {                              // world register: grade happens later
        o_composite = vec4(c, 1.0);
        return;
    }

    // ---- grade: lift / gamma / gain, then saturation
    c = max(c * u_gain3 + u_lift * (1.0 - c), 0.0);
    c = pow(c, 1.0 / max(u_gamma, vec3(1e-3)));
    float l = dot(c, vec3(0.299, 0.587, 0.114));
    c = mix(vec3(l), c, u_saturation);
    c *= 1.0 - u_blackout;

    o_composite = vec4(quantiseDither(c, u_colourBits, u_dither, gl_FragCoord.xy), 1.0);
}
