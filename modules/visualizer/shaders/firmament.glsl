#version 300 es
// firmament.glsl -- the dome of the firmament and the sky bodies. GLSL ES 3.00 (WebGL2).
// Parameters: style.armillary, style.sky_bodies (maps/style.json; the renderer carries the defaults).
//
// One file, four stages. The loader inserts ONE of these defines on the line after #version:
//   DOME_VS / DOME_FS  the subject's chart sphere (scene.armillary) centred on the soul at
//                      style.armillary.dome_radius: every ring, house line, degree tick and glyph
//                      stroke is a quad that this vertex stage widens ON SCREEN to a width given in
//                      degrees of sky (line_width_deg, minor_width_deg), so the strokes keep their
//                      width however far the sphere is and read as an impossibly distant structure.
//                      A stroke narrower than u_minPx internal pixels is drawn u_minPx wide and fainter
//                      in proportion (its coverage), so the thousands of ticks never break into dots.
//                      Graha orbs are round discs (kind 1). The endpoints are snapped to the PS1 grid
//                      of the internal framebuffer (style.snap_px) BEFORE the stroke is widened, so the
//                      lines crawl a whole cell at a time but never collapse to nothing.
//                      Drawn additively into the HDR scene buffer after the land (depth test, no depth
//                      write); alpha goes through MAX as the landmark mask that PASS_RAYS reads.
//   BODY_VS / BODY_FS  the real Moon and the Eye-moon: low-poly flat-faceted spheres hung in the sky,
//                      a surface map sampled NEAREST (any painter: see geometry.js BODY_PAINTERS),
//                      lit by the real Sun so the phase is right; washed into the daylight sky by
//                      style.sky_bodies.day_fade like the daytime Moon, dissolving into the haze low
//                      down; the Eye-moon also glows faintly silver-blue at night.

precision highp float;

vec2 snapPx(vec2 p, float cell) {
    float g = max(cell, 1.0);
    return floor(p / g + 0.5) * g;
}

// =================================================================== DOME_VS
#if defined(DOME_VS)

layout(location = 0) in vec3 a_pos;      // this end of the stroke (unit sphere, model frame)
layout(location = 1) in vec3 a_other;    // the other end
layout(location = 2) in vec2 a_corner;   // stroke: (side -1/+1, 0 start / 1 end); disc: corner (+-1, +-1)
layout(location = 3) in vec4 a_colour;   // rgb own colour (linear), a = 1 own colour, 0 the ring colour
layout(location = 4) in vec4 a_line;     // width (stroke) or radius (disc) in degrees, glow weight, kind

uniform mat4  u_model;                   // unit sphere -> world (sidereal turn, dome_radius)
uniform mat4  u_viewProj;
uniform vec2  u_internalRes;             // style.internal_res
uniform float u_snapPx;                  // style.snap_px
uniform float u_radius;                  // style.armillary.dome_radius
uniform float u_pxPerUnit;               // internal pixels per world unit at clip w = 1 (0.5 H proj[1][1])
uniform float u_minPx;                   // narrowest stroke drawn, internal pixels
uniform float u_minDiscPx;               // smallest orb radius drawn, internal pixels

out vec4  v_colour;
out vec3  v_dir;                         // world position over the radius (the dome is centred on the soul)
out vec2  v_disc;
out float v_kind;
out float v_cov;
out float v_weight;

vec2 toPx(vec4 c) { return (c.xy / c.w * 0.5 + 0.5) * u_internalRes; }

void main() {
    vec4 wA = u_model * vec4(a_pos, 1.0);
    vec4 cA = u_viewProj * wA;
    v_colour = a_colour;
    v_dir = wA.xyz / u_radius;
    v_kind = a_line.z;
    v_weight = a_line.y;
    v_disc = a_corner;
    v_cov = 1.0;
    float worldW = u_radius * radians(a_line.x);
    if (a_line.z > 0.5) {
        if (cA.w <= 1e-3) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; }
        float rpx = worldW * u_pxPerUnit / cA.w;
        float r = max(rpx, u_minDiscPx);
        vec2 p = snapPx(toPx(cA), u_snapPx) + a_corner * r;
        gl_Position = vec4((p / u_internalRes * 2.0 - 1.0) * cA.w, cA.z, cA.w);
        return;
    }
    vec4 cB = u_viewProj * (u_model * vec4(a_other, 1.0));
    // a stroke that reaches behind the camera is dropped (strokes are a few degrees long at most)
    if (cA.w <= 1e-3 || cB.w <= 1e-3) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; }
    vec2 sA = snapPx(toPx(cA), u_snapPx), sB = snapPx(toPx(cB), u_snapPx);
    vec2 d = a_corner.y > 0.5 ? sA - sB : sB - sA;                 // start -> end on screen
    float L = length(d);
    d = L > 1e-4 ? d / L : vec2(1.0, 0.0);
    float wpx = worldW * u_pxPerUnit / cA.w;
    float wd = max(wpx, u_minPx);
    v_cov = wpx / wd;
    // widen across the stroke, and extend each end by half the width (square caps close the joints)
    vec2 p = sA + vec2(-d.y, d.x) * (a_corner.x * 0.5 * wd) + d * ((a_corner.y > 0.5 ? 0.5 : -0.5) * wd);
    gl_Position = vec4((p / u_internalRes * 2.0 - 1.0) * cA.w, cA.z, cA.w);
}

// =================================================================== DOME_FS
#elif defined(DOME_FS)

in vec4  v_colour;
in vec3  v_dir;
in vec2  v_disc;
in float v_kind;
in float v_cov;
in float v_weight;
layout(location = 0) out vec4 o_colour;

uniform vec3  u_ringCol;                 // colour_day / colour_night blended by the Sun's weights (linear)
uniform float u_emit;                    // emissive_* x glow gain x breathing
uniform float u_ownGain;                 // Astrolog's own colours (glyphs, orbs) relative to the rings
uniform float u_opacity;                 // opacity_day / opacity_night blended
uniform float u_fadeDeg;                 // horizon_fade_deg: full above, nothing at the horizon
uniform float u_full;                    // 0 dome view .. 1 full view (the fade is lifted)
uniform float u_scatter;                 // sky_scatter_day x the day weight
uniform vec3  u_skyZenith;               // the blended sky behind it (as the sky pass paints it)
uniform vec3  u_skyHorizon;
uniform float u_minCov;                  // floor on a thin stroke's coverage

void main() {
    float r2 = dot(v_disc, v_disc);
    if (v_kind > 0.5 && r2 > 1.0) discard;
    float up = clamp(v_dir.y / max(length(v_dir), 1e-4), -1.0, 1.0);
    float alt = degrees(asin(up));
    float fade = mix(smoothstep(0.0, max(u_fadeDeg, 1e-3), alt), 1.0, u_full);
    vec3 col = v_colour.a > 0.5 ? v_colour.rgb * u_ownGain : u_ringCol;
    col *= u_emit * v_weight;
    if (v_kind > 0.5) col *= 0.75 + 0.5 * smoothstep(0.45, 0.9, r2);       // an orb: a brighter rim
    // by day the air between: the dome's colour is mixed toward the sky behind it
    vec3 sky = mix(u_skyHorizon, u_skyZenith, smoothstep(-0.02, 0.38, up));
    col = mix(col, sky, u_scatter);
    float a = u_opacity * fade * max(v_cov, u_minCov);
    if (a <= 0.002) discard;
    o_colour = vec4(col * a, a);
}

// =================================================================== BODY_VS
#elif defined(BODY_VS)

layout(location = 0) in vec3 a_position;   // unit sphere, flat facets
layout(location = 1) in vec3 a_normal;

uniform mat4  u_model;                     // placed in the sky about the camera, oriented, sized
uniform mat4  u_viewProj;
uniform vec2  u_internalRes;
uniform float u_snapPx;
uniform vec3  u_eye;

out vec3 v_obj;
out vec3 v_normalW;
out vec3 v_dirW;

void main() {
    vec4 w = u_model * vec4(a_position, 1.0);
    vec4 clip = u_viewProj * w;
    if (clip.w > 0.0) {
        vec2 px = snapPx((clip.xy / clip.w * 0.5 + 0.5) * u_internalRes, u_snapPx);
        clip.xy = (px / u_internalRes * 2.0 - 1.0) * clip.w;
    }
    gl_Position = clip;
    v_obj = a_position;
    // smooth shading over the low-poly silhouette: the terminator sweeps evenly across the face
    v_normalW = normalize(mat3(u_model) * a_position);
    v_dirW = w.xyz - u_eye;
}

// =================================================================== BODY_FS
#elif defined(BODY_FS)

in vec3 v_obj;
in vec3 v_normalW;
in vec3 v_dirW;
layout(location = 0) out vec4 o_colour;

uniform sampler2D u_surface;               // equirectangular surface map (sRGB bytes), NEAREST
uniform vec3  u_sunDir;                    // the real Sun (toward it)
uniform vec3  u_sunCol;                    // sunlight on the body (HDR)
uniform vec3  u_ambient;                   // light on its night side (earthshine)
uniform vec3  u_tint;                      // per body
uniform float u_day;                       // the day weight (day + half the golden hour)
uniform float u_dayFade;                   // style.sky_bodies.day_fade
uniform float u_vis;                       // 0 hidden .. 1 (full view, below the horizon)
uniform vec3  u_bodyDir;                   // from the viewer toward the body
uniform vec3  u_glow;                      // its own faint light (the Eye-moon at night)
uniform float u_hazeDeg;                   // it dissolves into the haze below this altitude
uniform float u_lowerFade;                 // and across its own lower part (0 off .. 1 the whole lower half)
uniform float u_radiusDeg;

void main() {
    // no depth here: the far side's facets are dropped so the near side alone shows
    if (dot(v_normalW, u_bodyDir) > 0.0) discard;
    vec3 p = normalize(v_obj);
    vec2 uv = vec2(atan(p.z, p.x) / 6.2831853 + 0.5, asin(clamp(p.y, -1.0, 1.0)) / 3.1415927 + 0.5);
    vec3 albedo = pow(texture(u_surface, uv).rgb, vec3(2.2));
    float lam = max(dot(normalize(v_normalW), normalize(u_sunDir)), 0.0);
    vec3 lit = albedo * u_tint * (u_sunCol * lam + u_ambient) + albedo * u_glow;
    // at night the whole disc hides what is behind it; by day only the sunlit part shows, pulled
    // toward the sky by day_fade (premultiplied: sky + a (lit - sky))
    float shows = max(smoothstep(0.0, 0.12, lam), clamp(dot(u_glow, vec3(4.0)), 0.0, 1.0));
    float a = mix(1.0, shows * (1.0 - u_dayFade), u_day) * u_vis;
    // the haze: low over the land, and across the body's own lower part
    vec3 dw = normalize(v_dirW);
    float alt = degrees(asin(clamp(dw.y, -1.0, 1.0)));
    float centreAlt = degrees(asin(clamp(u_bodyDir.y, -1.0, 1.0)));
    float rel = (alt - centreAlt) / max(u_radiusDeg, 1e-3);                     // -1 bottom .. 1 top
    a *= smoothstep(-0.5, u_hazeDeg, alt) * mix(1.0, smoothstep(-1.0, 0.1, rel), u_lowerFade);
    o_colour = vec4(lit * a, a);
}

#endif
