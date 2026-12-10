#version 300 es
// atmosphere_post.glsl -- the world around the soul and the modern lighting stack over the PS1
// image: crude geometry and textures, beautiful light. GLSL ES 3.00 (WebGL2).
// Design: docs/visualizer/style.md section 7. Parameters: maps/style.json (style.atmo_*, style.world_*,
// style.weather_*, style.post_*).
//
// One file, six passes. The loader inserts ONE of these defines on the line after #version:
//   PASS_WORLD   fragment for terrain, plinth, grass and mist cards; pairs with ps1_vertex.glsl
//                (snapped, affine) and adds per-fragment sun light, soft PCF shadows and sky ambient.
//                With u_landmark = 1 it draws the armillary: lit low-poly tubes with an HDR glow.
//                Alpha of the scene buffer is the landmark mask (0 sky and world, 1 armillary),
//                which PASS_FOG reads to cap the fog over it and PASS_RAYS to let it shine into the rays
//   PASS_FOG     full screen: exponential height fog in layered blue-green to amber, sun in-scatter,
//                the eastern horizon glow, and the soul's own light scattered in the fog
//   PASS_RAYS    full screen at half internal resolution: god rays from sky.light.key.*, sourced from
//                bright sky AND from the afterimage trails (fog and rays catch the trails)
//   PASS_BRIGHT  bloom prefilter (threshold with soft knee)
//   PASS_BLUR    separable 9-tap Gaussian (run H then V per bloom level, LINEAR filtering)
//   PASS_GRADE   composite + rays + bloom -> exposure -> filmic tone curve -> painterly grade ->
//                vignette -> style.grade_* -> PS1 ordered dither to style.colour_bits
// Full-screen passes pair with the full-screen triangle vertex shader quoted in afterimage_pass.glsl.
//
// Frame order (style.md 7.6): shadow map -> world (PASS_WORLD) + sky into HDR scene buffer with depth
// -> PASS_FOG -> soul, familiar, hidden layers -> afterimage_pass (u_postFollows = 1, HDR out)
// -> PASS_RAYS -> PASS_BRIGHT -> PASS_BLUR x levels -> PASS_GRADE -> native-res sheen layer -> blit NEAREST.
// HDR buffers are RGBA16F (EXT_color_buffer_float); without it, RGBA8 with exposure pre-applied.

precision highp float;
precision highp int;
precision highp sampler2DShadow;

// ------------------------------------------------------------------ shared helpers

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

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

// =================================================================== PASS_WORLD
#if defined(PASS_WORLD)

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

uniform sampler2D u_tex;               // world texture, style.world_texel_density, NEAREST
uniform float u_affine;                // style.affine (world uses style.world_affine)
uniform sampler2DShadow u_shadowMap;   // style.shadow_res square, depth compare LEQUAL, LINEAR
uniform mat4  u_lightViewProj;         // key light orthographic view-projection
uniform float u_shadowSoft;            // style.shadow_softness, PCF radius in shadow texels
uniform float u_shadowBias;            // style.shadow_bias
uniform vec3  u_sunDir;                // sky.light.key.dir (toward the light)
uniform vec3  u_sunColour;             // style.atmo_sun_colour x intensity (HDR)
uniform vec3  u_skyZenith;             // style.atmo_ambient_sky (hemisphere top)
uniform vec3  u_skyGround;             // style.atmo_ambient_ground (hemisphere bottom)
uniform vec3  u_rimColour;             // sky.light.rim.* (the lagna dawn behind the soul)
uniform vec3  u_cameraPos;
uniform vec3  u_albedoTint;            // per draw: terrain, plinth, grass, mist
uniform float u_emissive;              // per draw: embers and motes > 0
uniform float u_alphaCut;              // per draw: grass cards cut at this alpha
uniform float u_mistCard;              // per draw: 1 for mist cards (soft, unlit, additive share)
uniform float u_time;
uniform vec2  u_mistScroll;            // style.weather_wind (world units per second, xz)
uniform vec3  u_figurePos;             // soul centre, world
uniform vec3  u_figureLight;           // style.halo_colour x style.selflight (HDR)
uniform float u_figureLightRadius;     // style.world_figure_light_radius
uniform float u_landmark;              // per draw: 1 for the armillary (lit tubes + glow, mask = 1)
uniform float u_ridgeFrom;             // terrain: distance where the far ridgelines begin
uniform float u_ridgeDark;             // terrain: albedo multiplier on the far ridges (1 = off)
uniform float u_mote;                  // per draw: 1 for dust motes (additive specks of u_albedoTint)

float shadowPCF(vec3 pW, vec3 n) {
    vec4 lp = u_lightViewProj * vec4(pW + n * u_shadowBias * 4.0, 1.0);
    vec3 s = lp.xyz / lp.w * 0.5 + 0.5;
    if (any(lessThan(s.xy, vec2(0.0))) || any(greaterThan(s.xy, vec2(1.0)))) return 1.0;
    vec2 texel = 1.0 / vec2(textureSize(u_shadowMap, 0));
    float sum = 0.0;
    for (int y = -2; y <= 2; y++)
        for (int x = -2; x <= 2; x++)
            sum += texture(u_shadowMap, vec3(s.xy + vec2(x, y) * texel * u_shadowSoft * 0.5, s.z - u_shadowBias));
    return sum / 25.0;
}

void main() {
    if (u_mote > 0.5) {                // a dust mote: unlit speck, added; the mask alpha is kept
        o_colour = vec4(u_albedoTint, 0.0);
        return;
    }
    float invW = 1.0 / v_w;
    vec2 uv = mix(v_uvP, v_uvW * invW, u_affine);
    vec4 tex = texture(u_tex, uv + (u_mistCard > 0.5 ? u_mistScroll * u_time * 0.1 : vec2(0.0)));
    if (tex.a < u_alphaCut) discard;
    vec3 albedo = tex.rgb * u_albedoTint;

    if (u_landmark > 0.5) {
        // the armillary: hemisphere ambient and the key light on flat low-poly facets, a coarse
        // pixel grain from the world texture, and its own glow (u_emissive x the part's weight,
        // carried in the edge attribute: major rings 1, minor lines 0.6, orbs 1.7)
        vec3 Nl = normalize(v_normalW);
        float ndlL = max(dot(Nl, normalize(u_sunDir)), 0.0);
        vec3 ambL = mix(u_skyGround, u_skyZenith, 0.5 + 0.5 * Nl.y);
        float grain = 0.7 + 0.3 * tex.r;
        vec3 cL = u_albedoTint * grain * (ambL + u_sunColour * ndlL) + u_albedoTint * u_emissive * v_edge;
        o_colour = vec4(cL, 1.0);
        return;
    }
    // the far land darkens into ridgelines that read as silhouettes against the sky
    float far = smoothstep(u_ridgeFrom, u_ridgeFrom * 2.5, length(v_posW.xz));
    albedo *= mix(1.0, u_ridgeDark, far);

    if (u_mistCard > 0.5) {
        // mist card: lit by sky only, faded at its edges and near the camera; premultiplied
        float d = length(u_cameraPos - v_posW);
        float a = tex.a * smoothstep(1.5, 6.0, d) * u_albedoTint.r;
        vec3 c = mix(u_skyGround, u_skyZenith, 0.6) + u_sunColour * 0.15;
        o_colour = vec4(c * a, a * 0.5);
        return;
    }

    vec3 N = normalize(v_normalW);
    vec3 V = normalize(u_cameraPos - v_posW);
    float ndl = max(dot(N, normalize(u_sunDir)), 0.0);
    float sh = shadowPCF(v_posW, N);
    vec3 amb = mix(u_skyGround, u_skyZenith, 0.5 + 0.5 * N.y);           // sky-dome hemisphere
    float rim = pow(1.0 - max(dot(N, V), 0.0), 3.0);
    vec3 lit = albedo * (amb + u_sunColour * ndl * sh) + u_rimColour * rim * 0.5;
    // the soul lights the ground around it (inverse-square, soft)
    vec3 toF = u_figurePos - v_posW;
    float df = length(toF);
    lit += albedo * u_figureLight * max(dot(N, toF / max(df, 1e-3)), 0.0)
         / (1.0 + pow(df / max(u_figureLightRadius, 1e-3), 2.0));
    lit += albedo * u_emissive;
    o_colour = vec4(lit, 0.0);
}

// =================================================================== PASS_FOG
#elif defined(PASS_FOG)

in vec2 v_uv;
layout(location = 0) out vec4 o_colour;

uniform sampler2D u_scene;             // HDR sky + world
uniform sampler2D u_depth;             // world depth (DEPTH_COMPONENT24, NEAREST)
uniform mat4  u_invViewProj;
uniform vec3  u_cameraPos;
uniform float u_fogDensity;            // style.atmo_fog_density, per world unit at u_fogBaseY
uniform float u_fogFalloff;            // style.atmo_fog_height_falloff, per world unit of height
uniform float u_fogBaseY;              // style.atmo_fog_base_y
uniform vec3  u_fogNear;               // style.atmo_fog_near_colour (blue-green)
uniform vec3  u_fogMid;                // style.atmo_fog_mid_colour
uniform vec3  u_fogFar;                // style.atmo_fog_far_colour (amber toward the horizon)
uniform float u_fogMidDist;            // style.atmo_fog_mid_dist
uniform float u_fogFarDist;            // style.atmo_fog_far_dist
uniform float u_skyDist;               // distance assigned to sky pixels
uniform float u_skyVeil;               // style.sky_veil
uniform vec3  u_sunDir;
uniform vec3  u_inscatter;             // style.atmo_inscatter_colour x intensity (HDR)
uniform float u_inscatterPow;          // style.atmo_inscatter_power
uniform vec3  u_glowDir;               // east point, behind the soul
uniform vec3  u_glowColour;            // sky.horizon_glow.colour x intensity
uniform vec3  u_figurePos;
uniform vec3  u_figureGlow;            // style.halo_colour x style.selflight x style.atmo_figure_scatter
uniform float u_figureGlowRadius;      // style.atmo_figure_scatter_radius
uniform float u_lmFogCap;              // style.armillary.fog_cap_day/night: most of the armillary fog may hide
uniform float u_lmSinkTop;             // world y where the armillary starts to sink into the fog
uniform float u_lmSinkBottom;          // world y where it is gone
uniform float u_lmBaseY;               // the land line under it: the haze is the full cap here
uniform float u_lmTopY;                // its top: the haze is u_lmTopShare of the cap here
uniform float u_lmTopShare;            // style.armillary.fog_top_share
uniform vec3  u_lmCentre;              // its centre, world
uniform float u_lmRadius;              // its radius, world units
uniform vec3  u_lmGlow;                // the light it sheds into the fog (colour x halo_day/halo_night)
uniform float u_lmHazeDark;            // by day the veil over it is darker than the open fog, so the red stays deep

void main() {
    vec4 sceneA = texture(u_scene, v_uv);
    vec3 scene = sceneA.rgb;
    float landmark = sceneA.a;
    float z = texture(u_depth, v_uv).r;
    bool sky = z >= 0.99999;
    vec4 wp = u_invViewProj * vec4(vec3(v_uv, sky ? 0.9999 : z) * 2.0 - 1.0, 1.0);
    vec3 P = wp.xyz / wp.w;
    vec3 ray = P - u_cameraPos;
    float L = length(ray);
    vec3 dir = ray / max(L, 1e-4);
    if (sky) L = u_skyDist;

    // analytic optical depth of exponential height fog along the ray
    float k = u_fogFalloff;
    float h0 = u_cameraPos.y - u_fogBaseY;
    float dy = dir.y * L;
    float base = u_fogDensity * exp(-k * h0);
    float od = abs(k * dy) > 1e-4 ? base * L * (1.0 - exp(-k * dy)) / (k * dy) : base * L;
    float T = exp(-od);
    if (sky) T = mix(1.0, T, u_skyVeil);
    float Traw = exp(-od);
    // the armillary sits in the distance: a haze veils it, heaviest at its foot (the fog cap) and
    // thinning toward the top, and the foot sinks into the fog among the hills
    if (landmark > 0.5) {
        float up = smoothstep(u_lmBaseY, u_lmTopY, P.y);
        float cov = u_lmFogCap * mix(1.0, u_lmTopShare, up);
        cov = mix(cov, 1.0, smoothstep(u_lmSinkTop, u_lmSinkBottom, P.y));
        T = 1.0 - cov;
    }

    // layered fog colour by distance, then sun in-scatter, eastern glow, the soul's own light
    vec3 c = mix(u_fogNear, u_fogMid, smoothstep(0.0, u_fogMidDist, L));
    c = mix(c, u_fogFar, smoothstep(u_fogMidDist, u_fogFarDist, L));
    c += u_inscatter * pow(max(dot(dir, normalize(u_sunDir)), 0.0), u_inscatterPow);
    c += u_glowColour * pow(max(dot(dir, normalize(u_glowDir)), 0.0), 6.0);
    if (landmark > 0.5) c *= 1.0 - u_lmHazeDark;
    // the armillary as a light in the gloam: a broad soft halo of its colour scattered in the fog,
    // thicker low over the land
    vec3 toC = u_lmCentre - u_cameraPos;
    float dC = length(toC);
    float aC = acos(clamp(dot(dir, toC / max(dC, 1e-3)), -1.0, 1.0));
    float aR = asin(clamp(u_lmRadius / max(dC, 1e-3), 0.0, 0.99));
    float halo = 0.55 * exp(-pow(aC / (aR * 1.05), 4.0)) + 0.45 * exp(-pow(aC / (aR * 1.7), 2.0));
    halo *= mix(1.0, 0.4, smoothstep(0.0, 0.45, dir.y));
    vec3 glow = u_lmGlow * halo;
    vec3 toF = u_figurePos - u_cameraPos;
    float tF = dot(toF, dir);
    if (tF > 0.0 && tF < L + u_figureGlowRadius) {
        float d = length(toF - dir * tF);
        c += u_figureGlow * exp(-d * d / max(u_figureGlowRadius * u_figureGlowRadius, 1e-4));
    }
    // the halo lives in the fog along the whole ray (the veil over the sky dome does not hide it)
    o_colour = vec4(scene * T + c * (1.0 - T) + glow * (1.0 - Traw), landmark);
}

// =================================================================== PASS_RAYS
#elif defined(PASS_RAYS)

in vec2 v_uv;
layout(location = 0) out vec4 o_colour;

uniform sampler2D u_composite;         // HDR scene + soul + trails (afterimage_pass output)
uniform sampler2D u_depth;             // world depth
uniform sampler2D u_trail;             // soul afterimage history (+ familiar's, added by the loader)
uniform vec2  u_lightUV;               // screen position of sky.light.key.dir (may lie off screen)
uniform float u_lightFacing;           // smoothstep(0, 0.3, dot(view forward, key dir)): rays fade when the light is behind
uniform vec3  u_rayColour;             // style.atmo_sun_colour
uniform float u_threshold;             // style.post_rays_threshold (sky luminance that emits)
uniform float u_trailCatch;            // style.post_rays_trail_catch
uniform float u_density;               // style.post_rays_density (0.6..1: length of the march)
uniform float u_decay;                 // style.post_rays_decay per sample
uniform float u_exposure;              // style.post_rays_strength
uniform float u_mist;                  // style.weather_mist: thicker mist, softer and wider shafts
uniform sampler2D u_landmark;          // PASS_FOG output: alpha is the armillary mask
uniform float u_landmarkCatch;         // how much of the armillary's glow streams into the shafts

#define RAY_SAMPLES 32

vec3 source(vec2 uv) {
    float z = texture(u_depth, uv).r;
    vec3 c = texture(u_composite, uv).rgb;
    float skyM = step(0.99999, z) * max(luma(c) - u_threshold, 0.0);
    vec3 tr = texture(u_trail, uv).rgb * u_trailCatch;          // the trails shine into the shafts
    float lm = texture(u_landmark, uv).a;                       // so does the armillary's glow
    float l = luma(c);
    vec3 lmC = c * (lm * max(l - u_threshold, 0.0) / max(l, 1e-3)) * u_landmarkCatch;
    return u_rayColour * skyM + tr + lmC;
}

void main() {
    vec2 delta = (v_uv - u_lightUV) * (u_density / float(RAY_SAMPLES));
    vec2 uv = v_uv;
    float w = 1.0;
    vec3 acc = vec3(0.0);
    for (int i = 0; i < RAY_SAMPLES; i++) {
        uv -= delta;
        acc += source(clamp(uv, 0.0, 1.0)) * w;
        w *= u_decay;
    }
    acc *= u_exposure * u_lightFacing * (1.0 + 0.5 * u_mist) / float(RAY_SAMPLES);
    o_colour = vec4(acc, 1.0);
}

// =================================================================== PASS_BRIGHT
#elif defined(PASS_BRIGHT)

in vec2 v_uv;
layout(location = 0) out vec4 o_colour;
uniform sampler2D u_src;
uniform float u_threshold;             // style.post_bloom_threshold
uniform float u_knee;                  // style.post_bloom_knee

void main() {
    vec3 c = texture(u_src, v_uv).rgb;
    float l = luma(c);
    float soft = clamp(l - u_threshold + u_knee, 0.0, 2.0 * u_knee);
    soft = soft * soft / (4.0 * u_knee + 1e-4);
    float contrib = max(soft, l - u_threshold) / max(l, 1e-4);
    o_colour = vec4(c * contrib, 1.0);
}

// =================================================================== PASS_BLUR
#elif defined(PASS_BLUR)

in vec2 v_uv;
layout(location = 0) out vec4 o_colour;
uniform sampler2D u_src;               // LINEAR filtering: the bloom is the one smooth thing in the frame
uniform vec2  u_dir;                   // (1/w, 0) or (0, 1/h) of the source level

void main() {
    const float w0 = 0.2270270270, w1 = 0.3162162162, w2 = 0.0702702703;
    vec3 c = texture(u_src, v_uv).rgb * w0;
    c += texture(u_src, v_uv + u_dir * 1.3846153846).rgb * w1;
    c += texture(u_src, v_uv - u_dir * 1.3846153846).rgb * w1;
    c += texture(u_src, v_uv + u_dir * 3.2307692308).rgb * w2;
    c += texture(u_src, v_uv - u_dir * 3.2307692308).rgb * w2;
    o_colour = vec4(c, 1.0);
}

// =================================================================== PASS_GRADE
#elif defined(PASS_GRADE)

in vec2 v_uv;
layout(location = 0) out vec4 o_colour;

uniform sampler2D u_composite;
uniform sampler2D u_rays;              // half resolution, LINEAR
uniform sampler2D u_bloom;             // sum of blurred levels, LINEAR
uniform float u_bloomStrength;         // style.post_bloom_strength
uniform float u_exposure;              // style.post_exposure (stops)
uniform vec3  u_shadowTint;            // style.post_grade_shadows, multiplier (teal)
uniform vec3  u_highTint;              // style.post_grade_highlights, multiplier (amber)
uniform float u_splitBalance;          // style.post_grade_balance
uniform float u_contrast;              // style.post_grade_contrast
uniform float u_midSat;                // style.post_grade_mid_saturation
uniform float u_vignette;              // style.post_vignette
uniform vec3  u_lift;                  // style.grade_lift
uniform vec3  u_gamma;                 // style.grade_gamma
uniform vec3  u_gain3;                 // style.grade_gain
uniform float u_warmth;                // style.grade_warmth
uniform float u_saturation;            // style.grade_saturation
uniform float u_colourBits;            // style.colour_bits
uniform float u_dither;                // style.post_dither (world gradients want a full dither)
uniform float u_blackout;              // camera cut frame

vec3 filmic(vec3 x) {                  // fitted ACES-like curve (Narkowicz 2015)
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void main() {
    vec3 c = texture(u_composite, v_uv).rgb
           + texture(u_rays, v_uv).rgb
           + texture(u_bloom, v_uv).rgb * u_bloomStrength;
    c *= exp2(u_exposure);
    c = filmic(c);

    // painterly split tone: shadows toward teal, highlights toward amber
    float l = luma(c);
    float hw = smoothstep(u_splitBalance - 0.25, u_splitBalance + 0.35, l);
    c *= mix(u_shadowTint, u_highTint, hw);     // multipliers near 1: teal below, amber above
    // S-curve contrast about mid grey, midtone saturation
    c = clamp((c - 0.5) * u_contrast + 0.5, 0.0, 1.0);
    l = luma(c);
    float mid = 1.0 - abs(l - 0.5) * 2.0;
    c = mix(vec3(l), c, 1.0 + (u_midSat - 1.0) * mid);
    // vignette
    vec2 q = v_uv - 0.5;
    c *= 1.0 - u_vignette * dot(q, q) * 2.0;

    // style.grade_*: lift / gamma / gain, warmth, final saturation
    vec3 gain = u_gain3 * vec3(1.0 + u_warmth, 1.0, 1.0 - u_warmth);
    c = max(c * gain + u_lift * (1.0 - c), 0.0);
    c = pow(c, 1.0 / max(u_gamma, vec3(1e-3)));
    l = luma(c);
    c = mix(vec3(l), c, u_saturation);
    c *= 1.0 - u_blackout;

    o_colour = vec4(quantiseDither(c, u_colourBits, u_dither, gl_FragCoord.xy), 1.0);
}

#endif
