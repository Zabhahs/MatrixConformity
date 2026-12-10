#version 300 es
// hologram_fragment.glsl -- fragment stage of the soul's body: the angelic hologram, written into
// the low internal framebuffer. GLSL ES 3.00 (WebGL2). Pairs with ps1_vertex.glsl.
// Design: docs/visualizer/style.md sections 2-3. Parameters: maps/style.json.
//
// Blend state expected (premultiplied output; alpha carries the non-additive share):
//   gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
//   style.blend_additive = 1 -> pure additive (B + F), 0 -> ordinary translucency.
//   The subtractive ghost layer (B - F) uses blendEquation(FUNC_REVERSE_SUBTRACT) with the same
//   shader and u_additive = 1.
//
// Order of operations per fragment:
//   affine UV and Gouraud colour -> texture (nearest, palette-baked) -> tint and self-light
//   -> Fresnel opacity -> scanlines, interference band, dropout, flicker, beat kick
//   -> chromatic separation (each channel evaluates the opacity field at its own screen offset)
//   -> fog -> screen-door stipple -> premultiply -> PS1 ordered dither to style.colour_bits.
//
// Layers drawn with this program (style.md sections 3, 5, 8): the body (u_membrane = 0), the
// membrane over the inner figure (u_membrane = 1: thin-film interference over the stretched
// surface, subsurface glow, thinning where pushed), ghost poses and hidden traits (u_layerGain),
// and the familiar (its own tint, scan phase and band speed).
//
// The metal sheen (metal.*, metal_sheen.glsl) is optional. Define STYLE_WITH_METAL and paste the
// text of metal_sheen.glsl at the line marked METAL_SHEEN_INCLUDE. With u_sheenOnly = 1 the same
// program draws only the sheen, for the native-resolution sheen layer (style.sheen_res_mix).

precision highp float;
precision highp int;

// ---- varyings from ps1_vertex.glsl
in vec2  v_uvW;
in vec2  v_uvP;
in vec4  v_gouraudW;
in float v_fogW;
in float v_w;
in vec3  v_posW;
in vec3  v_posObj;
in vec3  v_normalW;
in vec4  v_tangentW;
in float v_edge;
in float v_stretch;
in float v_melt;

layout(location = 0) out vec4 o_colour;

// ---- frame
uniform float u_time;              // seconds
uniform vec2  u_targetRes;         // resolution of the target being drawn (internal or native)
uniform float u_pxScale;           // internal pixels per target pixel (1 internal, <1 native layer)
uniform vec3  u_cameraPos;

// ---- PS1 surface
uniform sampler2D u_tex;           // style.texture_res square, palette-baked, NEAREST, no mips
uniform float u_texMix;            // style.texture_mix
uniform float u_affine;            // style.affine: 0 perspective-correct .. 1 fully affine
uniform float u_colourBits;        // style.colour_bits (5 = 15-bit colour)
uniform float u_ditherStrength;    // style.dither
uniform float u_facet;             // style.facet
uniform vec3  u_fogColour;         // style.void_colour

// ---- hologram
uniform vec3  u_tint;              // style.tint (linear)
uniform vec3  u_rimTint;           // style.rim_tint (linear)
uniform float u_selfLight;         // style.selflight
uniform float u_opacityFace;       // style.opacity_face
uniform float u_opacityRim;        // style.opacity_rim
uniform float u_fresnelPow;        // style.fresnel_power
uniform float u_additive;          // style.blend_additive
uniform float u_screenDoor;        // style.screen_door
uniform float u_scanDensity;       // style.scan_density, lines per internal-frame height
uniform float u_scanSpeed;         // style.scan_speed, lines per second (signed)
uniform float u_scanDepth;         // style.scan_depth 0..1
uniform float u_bandAmp;           // style.band_amp 0..1
uniform float u_bandSpeed;         // style.band_speed, frame heights per second (signed)
uniform float u_bandWidth;         // style.band_width, fraction of frame height
uniform float u_chromaPx;          // style.chroma_px, internal pixels
uniform float u_chromaAngle;       // style.chroma_angle, radians
uniform float u_chromaRed;         // style.chroma_red, extra red displacement multiplier
uniform float u_flickerAmt;        // style.flicker
uniform float u_flickerHz;         // style.flicker_hz
uniform float u_dropoutRate;       // style.dropout_rate, events per second per row block
uniform float u_dropoutLen;        // style.dropout_len_s
uniform float u_dropoutRows;       // style.dropout_rows, rows per block (internal pixels)
uniform float u_pulsePhase;        // motion.pulse_phase 0..1 sawtooth
uniform float u_pulseKick;         // style.pulse_kick
uniform float u_layerGain;         // 1 body; style.ghost_gain for ghost and hidden layers
uniform float u_scanPhase;         // style.scan_phase (soul 0, familiar style.familiar_scan_phase)

// ---- membrane and melt (style.md section 5)
uniform int   u_membrane;          // 1 when drawing the membrane layer
uniform vec3  u_sssColour;         // style.membrane_sss_colour (linear)
uniform float u_sss;               // style.membrane_sss 0..1
uniform float u_filmFreq;          // style.membrane_film: interference fringes across the stretch
uniform float u_thinning;          // style.membrane_thinning: opacity lost where stretched
uniform float u_dissolve;          // style.melt_dissolve: share of melted surface dithered away
uniform float u_tear;              // style.tear_open 0..1: the membrane opens at the most stretched point

// ---- sheen
uniform float u_sheenResMix;       // style.sheen_res_mix: share of sheen drawn at native res
uniform int   u_sheenOnly;         // 1: draw only the sheen (native-resolution layer)
uniform float u_sheenDither;       // style.sheen_dither

#ifdef STYLE_WITH_METAL
// METAL_SHEEN_INCLUDE
uniform MetalMaterial u_metals[METAL_COUNT];
uniform MetalGlobals  u_metalG;
uniform vec3  u_keyDir;            // sky.light.key.dir
uniform vec3  u_keyRadiance;       // sky.light.key.colour * intensity
uniform vec3  u_envRim;            // sky horizon radiance
#endif

// ------------------------------------------------------------------ helpers

// PS1 GPU 4x4 dither table, in 8-bit units (added before truncation to 5 bits).
const mat4 PS1_DITHER = mat4(
    -4.0,  2.0, -3.0,  3.0,
     0.0, -2.0,  1.0, -1.0,
    -3.0,  3.0, -4.0,  2.0,
     1.0, -1.0,  0.0, -2.0);   // column-major: PS1_DITHER[x][y]

float ps1Dither(vec2 fragCoord) {
    ivec2 i = ivec2(mod(floor(fragCoord), 4.0));
    return PS1_DITHER[i.x][i.y];
}

// Quantise a 0..1 colour to `bits` per channel with the PS1 ordered dither.
vec3 quantiseDither(vec3 c, float bits, float strength, vec2 fragCoord) {
    float levels = exp2(bits);
    float step8 = 256.0 / levels;                         // 8 for 5-bit
    float d = ps1Dither(fragCoord) * (step8 / 8.0) * strength;
    vec3 c8 = clamp(c * 255.0 + d, 0.0, 255.0);
    vec3 q = floor(c8 / step8);
    return q / (levels - 1.0);
}

// Normalised 4x4 Bayer threshold in (0,1) for the screen-door stipple.
float bayer4(vec2 fragCoord) {
    return (ps1Dither(fragCoord) + 4.5) / 8.0;
}

float hash11(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hash21(vec2 p)  { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

// Opacity field of the hologram at internal-pixel coordinate px, given the Fresnel value there.
float holoField(vec2 px, float fres) {
    float H = u_targetRes.y * u_pxScale;                  // internal frame height in pixels
    // Fresnel-weighted base opacity
    float op = mix(u_opacityFace, u_opacityRim, pow(clamp(fres, 0.0, 1.0), u_fresnelPow));
    // scanlines: rolling cosine bands, u_scanDensity per frame height
    float sl = 0.5 + 0.5 * cos(6.2831853 * (px.y * u_scanDensity / H - u_time * u_scanSpeed + u_scanPhase));
    op *= 1.0 - u_scanDepth * sl;
    // interference band: one bright, slow, wide band travelling up the frame
    float by = fract(px.y / H - u_time * u_bandSpeed);
    float band = exp(-pow((by - 0.5) / max(u_bandWidth, 1e-3), 2.0));
    op *= 1.0 + u_bandAmp * (band - 0.25);
    // dropout: row blocks go dark for u_dropoutLen seconds
    float block = floor(px.y / max(u_dropoutRows, 1.0));
    float slot = floor(u_time / max(u_dropoutLen, 1e-3));
    float p = clamp(u_dropoutRate * u_dropoutLen, 0.0, 1.0);
    op *= step(p, hash21(vec2(block, slot)));
    return max(op, 0.0);
}

void main() {
    vec2 frag = gl_FragCoord.xy;
    vec2 px = frag * u_pxScale;                           // internal-pixel coordinates

    // ---- affine vs perspective-correct interpolation
    float invW = 1.0 / v_w;
    vec2 uvAff = v_uvW * invW;
    vec2 uv = mix(v_uvP, uvAff, u_affine);
    vec4 gour = v_gouraudW * invW;                        // always screen-linear (Gouraud)
    float fog = v_fogW * invW;
    float fres = gour.a;

    // ---- normal (smooth or faceted) for the sheen
    vec3 flatN = normalize(cross(dFdx(v_posW), dFdy(v_posW)));
    vec3 N = normalize(mix(normalize(v_normalW), flatN, u_facet));
    vec3 V = normalize(u_cameraPos - v_posW);

    // ---- sheen
    vec3 sheen = vec3(0.0);
    float bodyAtten = 1.0;
#ifdef STYLE_WITH_METAL
    sheen = metalSheen(N, normalize(v_tangentW.xyz), V, normalize(u_keyDir), u_keyRadiance, u_envRim,
                       v_posObj, 0.0, v_edge, u_time, u_metals, u_metalG, bodyAtten);
#endif

    if (u_sheenOnly == 1) {
        // native-resolution sheen layer: sharp in shape, still 15-bit in colour
        vec3 s = sheen * u_sheenResMix * (1.0 - fog);
        s = quantiseDither(s, u_colourBits, u_sheenDither, frag);
        o_colour = vec4(s, 0.0);                          // additive
        return;
    }

    // ---- melt: the melted surface is dithered away (ordered, so it dissolves in a stipple)
    if (v_melt * u_dissolve > bayer4(px) * 0.999 + 0.0005) discard;

    // ---- body colour: Gouraud x texture x tint, plus self-light, rim tint at grazing angles
    vec3 texel = texture(u_tex, uv).rgb;
    vec3 body = gour.rgb * mix(vec3(1.0), texel, u_texMix) * u_tint;
    body += u_tint * u_selfLight * 0.25;
    body = mix(body, body + u_rimTint, pow(fres, 3.0));
    body = body * bodyAtten + sheen * (1.0 - u_sheenResMix);

    float membraneOp = 1.0;
    if (u_membrane == 1) {
        // tear: the most stretched part of the membrane opens (ragged with the dither edge)
        if (u_tear > 0.0 && v_stretch > 1.0 - 0.6 * u_tear + 0.08 * (bayer4(px) - 0.5)) discard;
        // thin-film interference: film thickness falls as the membrane stretches
        float thick = 1.0 - 0.8 * v_stretch;
        float ph = u_filmFreq * thick + fres * 1.5;
        vec3 film = 0.5 + 0.5 * cos(6.2831853 * (ph + vec3(0.0, 0.33, 0.67)));
        // subsurface: light that has crossed the membrane, strongest face-on and where thin
        vec3 sss = u_sssColour * u_sss * (1.0 - fres) * (0.5 + 0.5 * v_stretch);
        body = body * mix(vec3(1.0), film, 0.6) + sss;
        membraneOp = 1.0 - u_thinning * v_stretch;
    }

    // ---- chromatic separation: each channel samples the opacity field at its own offset
    vec2 dir = vec2(cos(u_chromaAngle), sin(u_chromaAngle)) * u_chromaPx;
    vec2 oR = dir * (1.0 + u_chromaRed);
    vec2 oB = -dir;
    // Fresnel at an offset, extrapolated from its screen derivatives (per internal pixel)
    vec2 dF = vec2(dFdx(fres), dFdy(fres)) / max(u_pxScale, 1e-4);
    float fR = fres + dot(dF, oR);
    float fB = fres + dot(dF, oB);
    vec3 op = vec3(holoField(px + oR, fR), holoField(px, fres), holoField(px + oB, fB));

    // ---- flicker (whole figure, per flicker tick) and beat kick (motion.pulse_phase)
    float tick = floor(u_time * u_flickerHz);
    float fl = 1.0 - u_flickerAmt * pow(hash11(tick), 2.0);
    float kick = 1.0 + u_pulseKick * exp(-8.0 * u_pulsePhase);
    op *= fl * kick * u_layerGain * membraneOp;

    // ---- fog: the figure fades into the void by losing opacity
    op *= 1.0 - fog;

    // ---- screen-door stipple (mesh transparency): opacity becomes on/off per pixel
    float a = dot(op, vec3(0.3333));
    float aDoor = step(bayer4(px), a);
    float aOut = mix(a, aDoor, u_screenDoor);
    vec3 opOut = mix(op, vec3(aDoor), u_screenDoor);
    if (aOut <= 0.0 && dot(opOut, vec3(1.0)) <= 0.0) discard;

    // ---- premultiply per channel, dither to style.colour_bits
    vec3 rgb = body * opOut;
    rgb = quantiseDither(rgb, u_colourBits, u_ditherStrength, frag);
    o_colour = vec4(rgb, clamp(aOut, 0.0, 1.0) * (1.0 - u_additive));
}
