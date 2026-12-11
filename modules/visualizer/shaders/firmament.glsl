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
//                      Every ring carries a soft HDR halo u_haloPx wide (its peak u_halo: halo_day /
//                      halo_night), a faint glow on the sky; the ticks, glyphs and orbs have none. Away
//                      from the zenith the air veils it all (u_veil), down to horizon_floor. The halos
//                      are a pass of their own (u_pass 0) before the cores (u_pass 1): each segment's
//                      halo is a capsule about it, blended by MAX, so the halos of a ring's segments
//                      meet seamlessly and the thousands of ticks never pile up into a glare.
//                      Graha orbs are round discs (kind 1). The endpoints are snapped to the PS1 grid
//                      of the internal framebuffer (style.snap_px) BEFORE the stroke is widened, so the
//                      lines crawl a whole cell at a time but never collapse to nothing.
//                      Drawn into the HDR scene buffer after the land (depth test, no depth write): the
//                      cores premultiplied over what is behind (so by day the pale rose takes the place
//                      of the blue rather than tinting it violet), the halos by MAX; alpha goes through
//                      MAX as the landmark mask that PASS_RAYS reads.
//   BODY_VS / BODY_FS  the real Moon and the Eye-moon: low-poly spheres hung in the sky with a surface
//                      map (any painter: see geometry.js BODY_PAINTERS). The Moon is lit by the real
//                      Sun so the phase is right, washed into the daylight sky by day_fade. The
//                      Eye-moon is a veil (u_veil): a pale disc barely apart from the sky, as if seen
//                      through thick air, its edge an exact circle on screen; its surface a flat map of
//                      its face as seen (u_faceMode, the engraving of eye_moon_pattern.js) or a sphere
//                      map; the real Sun only brightens its sunlit side and limb (no dark terminator),
//                      the far side melts into the sky, the lower third into the haze; pale powder-blue
//                      by day, pale peach at golden hour; at night a glowing cream-white face, the
//                      brightest thing in the sky, its engraving grey-blue, its limb soft.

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
uniform float u_haloPx;                  // halo width beyond the core, each side, internal pixels
uniform float u_pass;                    // 0 the halos, 1 the cores

out vec4  v_colour;
out vec3  v_dir;                         // world position over the radius (the dome is centred on the soul)
out vec2  v_disc;
out float v_kind;
out float v_cov;
out float v_weight;
out float v_tick;                        // 1 a degree tick
out float v_across;                      // stroke: signed internal pixels from the centre line
out float v_halfCore;                    // stroke: half the core width; disc: the core radius, pixels
out float v_along;                       // stroke: internal pixels along it from its start
flat out float v_len;                    // stroke: its length on screen, internal pixels

vec2 toPx(vec4 c) { return (c.xy / c.w * 0.5 + 0.5) * u_internalRes; }

void main() {
    vec4 wA = u_model * vec4(a_pos, 1.0);
    vec4 cA = u_viewProj * wA;
    v_colour = a_colour;
    v_dir = wA.xyz / u_radius;
    v_kind = a_line.z;
    v_weight = a_line.y;
    v_tick = a_line.w;
    v_disc = a_corner;
    v_cov = 1.0;
    v_across = 0.0;
    v_along = 0.0;
    v_len = 0.0;
    float halo = u_pass < 0.5 ? u_haloPx : 0.0;
    float worldW = u_radius * radians(a_line.x);
    if (a_line.z > 0.5) {
        if (cA.w <= 1e-3) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); return; }
        float rpx = worldW * u_pxPerUnit / cA.w;
        float r = max(rpx, u_minDiscPx);
        float rt = r + halo;
        v_disc = a_corner * (rt / r);                               // 1 at the core's edge
        v_halfCore = r;
        vec2 p = snapPx(toPx(cA), u_snapPx) + a_corner * rt;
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
    float hw = 0.5 * wd + halo;
    v_across = a_corner.x * hw;
    v_halfCore = 0.5 * wd;
    v_len = L;
    // widen across the stroke (to its halo in the halo pass), and extend each end by as much:
    // square caps close the cores' joints, round capsules the halos'
    float ext = a_corner.y > 0.5 ? hw : -hw;
    v_along = a_corner.y > 0.5 ? L + hw : -hw;
    vec2 p = sA + vec2(-d.y, d.x) * (a_corner.x * hw) + d * ext;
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
in float v_tick;
in float v_across;
in float v_halfCore;
in float v_along;
flat in float v_len;
layout(location = 0) out vec4 o_colour;

uniform vec3  u_ringCol;                 // colour_day / colour_night blended by the Sun's weights (linear)
uniform float u_emit;                    // emissive_* x glow gain x breathing
uniform float u_ownGain;                 // Astrolog's own colours (glyphs, orbs) relative to the rings
uniform float u_opacity;                 // opacity_day / opacity_night blended
uniform float u_fadeDeg;                 // horizon_fade_deg: full above, down to u_fadeFloor at the horizon
uniform float u_fadeFloor;               // horizon_floor: the share left at the horizon (the land's edge)
uniform float u_full;                    // 0 dome view .. 1 full view (the fade is lifted)
uniform float u_scatter;                 // sky_scatter_day x the day weight
uniform vec3  u_skyZenith;               // the blended sky behind it (as the sky pass paints it)
uniform vec3  u_skyHorizon;
uniform float u_minCov;                  // floor on a thin stroke's coverage
uniform float u_halo;                    // halo_day / halo_night blended: the halo's peak against the core
uniform float u_haloPx;
uniform float u_pass;
uniform float u_veil;                    // zenith_veil x (1 - day): the air veils the dome away from the zenith
uniform float u_ownAlpha;                // glyph_opacity (1 by day): Astrolog's own colours, quieter
uniform float u_ownSky;                  // their share drawn toward the sky's hue (0 by day)

void main() {
    // the distance beyond the core, in internal pixels: across a stroke (and past its ends, a
    // capsule, in the halo pass) or out from an orb's rim
    float r2 = dot(v_disc, v_disc);
    float out_;
    if (v_kind > 0.5) {
        out_ = max(sqrt(r2) - 1.0, 0.0) * v_halfCore;
    } else {
        float past = u_pass < 0.5 ? max(max(-v_along, v_along - v_len), 0.0) : 0.0;
        out_ = max(length(vec2(abs(v_across), past)) - v_halfCore, 0.0);
    }
    if (u_pass > 0.5 && v_kind > 0.5 && r2 > 1.0) discard;
    // the halo is the rings' alone: glyphs, orbs and ticks have none
    bool ownCol = v_colour.a > 0.5;
    float halo = u_halo * exp(-out_ * out_ / max(0.2 * u_haloPx * u_haloPx, 1e-3)) * (ownCol || v_tick > 0.5 ? 0.0 : 1.0);
    if (u_pass < 0.5 && halo < 0.004) discard;
    float up = clamp(v_dir.y / max(length(v_dir), 1e-4), -1.0, 1.0);
    float alt = degrees(asin(up));
    float fade = mix(u_fadeFloor, 1.0, smoothstep(0.0, max(u_fadeDeg, 1e-3), alt)) * smoothstep(-1.0, 0.0, alt);
    // the atmospheric veil: away from the zenith the air thickens over the dome, so its lower half
    // dissolves into the gloam (alpha), its colour drawn toward the sky's (below)
    float zen = smoothstep(5.0, 80.0, alt);
    float veil = u_veil * (1.0 - zen);
    fade *= 1.0 - veil;
    if (v_tick > 0.5) fade *= fade;                                     // the ticks fade sooner
    fade = mix(fade, 1.0, u_full);
    vec3 sky = mix(u_skyHorizon, u_skyZenith, smoothstep(-0.02, 0.38, up));
    const vec3 LUM = vec3(0.2126, 0.7152, 0.0722);
    // the sky's hue at a given brightness
    vec3 skyHue = sky / max(dot(sky, LUM), 1e-4);
    // Astrolog's own colours (glyphs, orbs): the darkest (pure blue) lifted a little so they read,
    // then drawn toward the sky's hue like the dome itself
    vec3 own = v_colour.rgb + 0.1 * (1.0 - dot(v_colour.rgb, LUM));
    own = mix(own, skyHue * dot(own, LUM), u_ownSky);
    vec3 col = ownCol ? own * u_ownGain : u_ringCol;
    col *= u_emit * v_weight;
    if (v_kind > 0.5) col *= 0.75 + 0.5 * smoothstep(0.45, 0.9, r2);       // an orb: a brighter rim
    col = mix(col, skyHue * dot(col, LUM), 0.35 * veil);
    // by day the air between: the dome is washed toward a pale, faintly tinted veil of the sky's
    // brightness, so it reads pale rose against the cobalt rather than taking the sky's blue
    float skyB = max(sky.r, max(sky.g, sky.b));
    vec3 hue = col / max(max(col.r, max(col.g, col.b)), 1e-4);
    col = mix(col, skyB * 1.25 * mix(vec3(1.0), hue, 0.35), u_scatter);
    float cov = max(v_cov, u_minCov);
    if (u_pass < 0.5) {
        // the halo: light only (alpha 0 leaves the landmark mask to the cores), MAX-blended
        float h = u_opacity * fade * halo * sqrt(cov);
        if (h <= 0.002) discard;
        o_colour = vec4(col * h, 0.0);
        return;
    }
    float a = u_opacity * fade * cov * (ownCol ? u_ownAlpha : 1.0);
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

uniform sampler2D u_surface;               // surface map (sRGB bytes), NEAREST: equirectangular, or the face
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
uniform vec4  u_warm;                      // rgb a warm light, a its share (the Moon: unused, 0)
// the Eye-moon's veil (u_veil 1): a pale disc barely apart from the sky, as if through thick air
uniform float u_veil;
uniform vec3  u_veilCol;                   // its colour for the hour (day, golden, night blended)
uniform float u_veilAlpha;                 // and how much of the sky it hides
uniform vec2  u_shade;                     // brightness away from / toward the real Sun (no terminator)
uniform float u_melt;                      // how far the side away from the Sun melts into the sky (0 .. 1)
uniform float u_cover;                     // how much of the sky behind it the veil hides (1), or adds to (0)
uniform vec3  u_inkCol;                    // the engraving's darker strokes take this colour (u_ink of it)
uniform float u_ink;
uniform float u_edgeSoft;                  // the limb's softness (share of the radius); 0 crisp
uniform float u_halo;                      // a soft glow just outside the limb (share of u_veilCol)
uniform vec3  u_baseAlbedo;                // the surface's own base colour (linear): the map's relief over it
uniform vec3  u_hazeCol;                   // the pale haze its lower third dissolves into
uniform float u_faceMode;                  // 1: u_surface is the face as seen, the disc filling the square
uniform vec3  u_discRight;                 // the disc's right and up across the screen
uniform vec3  u_discUp;

void main() {
    // no depth here: the far side's facets are dropped so the near side alone shows
    if (dot(v_normalW, u_bodyDir) > 0.0) discard;
    vec3 p = normalize(v_obj);
    vec2 uv = vec2(atan(p.z, p.x) / 6.2831853 + 0.5, asin(clamp(p.y, -1.0, 1.0)) / 3.1415927 + 0.5);
    vec3 albedo = pow(texture(u_surface, uv).rgb, vec3(2.2));
    vec3 dw = normalize(v_dirW);
    float alt = degrees(asin(clamp(dw.y, -1.0, 1.0)));
    float centreAlt = degrees(asin(clamp(u_bodyDir.y, -1.0, 1.0)));
    float rel = (alt - centreAlt) / max(u_radiusDeg, 1e-3);                     // -1 bottom .. 1 top
    if (u_veil > 0.5) {
        // the place on the disc from the view ray: 0 at the centre, 1 at the limb, an exact circle of
        // u_radiusDeg (the mesh's silhouette lies a little outside it); a flat disc facing the viewer,
        // so the face's map lies on it as a painting would
        vec3 c = normalize(u_bodyDir);
        float ca = max(dot(dw, c), 1e-3);
        vec3 np = (dw - c * ca) / (ca * tan(radians(u_radiusDeg)));
        float r = length(np);
        if (r > 1.0) {
            // the glow round the limb (the mesh's silhouette reaches a little past it)
            float gl = u_halo * pow(1.0 - smoothstep(1.0, 1.06, r), 2.0) * smoothstep(-0.5, u_hazeDeg, alt) * u_vis;
            if (gl <= 0.0) discard;
            o_colour = vec4(u_veilCol * gl, 0.0);
            return;
        }
        vec3 sp = u_sunDir - c * dot(u_sunDir, c);
        sp = length(sp) > 1e-3 ? normalize(sp) : u_discUp;
        float side = r > 1e-4 ? dot(np, sp) / r : 0.0;                // -1 away from the Sun .. 1 toward it
        vec3 surf = albedo;
        if (u_faceMode > 0.5) {
            vec2 q = vec2(dot(np, u_discRight), dot(np, u_discUp));    // -1..1 across the disc
            surf = pow(texture(u_surface, vec2(0.5 + 0.5 * q.x, 0.5 - 0.5 * q.y)).rgb, vec3(2.2));
        }
        // the hour's colour, carrying the surface's relief (its colour over the base colour)
        vec3 relief = surf / max(u_baseAlbedo, vec3(1e-3));
        vec3 col = relief * u_veilCol;
        // the darker strokes in the ink colour (the night's grey-blue engraving on the cream face)
        float lr = dot(relief, vec3(0.3, 0.55, 0.15));
        col = mix(col, u_inkCol * lr, u_ink * clamp((1.0 - lr) * 2.5, 0.0, 1.0));
        // the real Sun: a gentle brightening toward its side, never a dark terminator; the sunlit limb
        // crisp and a touch brighter; the far side melting into the sky with no edge
        col *= mix(u_shade.x, u_shade.y, smoothstep(-1.0, 1.0, side * r));
        float limb = smoothstep(0.88, 0.985, r) * smoothstep(0.15, 0.8, side);
        col *= 1.0 + 0.3 * limb;
        float edge = 1.0 - smoothstep(1.0 - u_edgeSoft, 1.0, r);
        float a = min(1.0, u_veilAlpha * (1.0 + 0.5 * limb)) * edge;
        a *= 1.0 - u_melt * smoothstep(0.25, 1.0, r) * (1.0 - smoothstep(-0.4, 0.5, side));
        // the lower third dissolves into a pale haze (the cloud bank passes over it after)
        float low = 1.0 - smoothstep(-0.95, -0.25, rel);
        col = mix(col, u_hazeCol, 0.75 * low);
        a *= (1.0 - 0.65 * low) * smoothstep(-0.5, u_hazeDeg, alt) * u_vis;
        // the glow outside the limb begins under its soft edge, so the two meet without a seam
        float glow = u_halo * (1.0 - edge) * smoothstep(-0.5, u_hazeDeg, alt) * u_vis;
        o_colour = vec4(col * a + u_veilCol * glow, a * u_cover);
        return;
    }
    float lam = max(dot(normalize(v_normalW), normalize(u_sunDir)), 0.0);
    vec3 lit = albedo * u_tint * (u_sunCol * lam + u_ambient) + albedo * u_glow;
    // golden hour: the low light floods it warm, the engraving still shows through its brightness
    float lum = dot(albedo, vec3(0.3, 0.55, 0.15)) * 2.0;           // about 1 on the pale blue face
    lit = mix(lit, u_warm.rgb * lum * (0.75 + 0.25 * lam), u_warm.a);
    // at night the whole disc hides what is behind it; by day only the sunlit part shows, pulled
    // toward the sky by day_fade (premultiplied: sky + a (lit - sky))
    float shows = max(max(smoothstep(0.0, 0.12, lam), clamp(dot(u_glow, vec3(4.0)), 0.0, 1.0)), u_warm.a);
    float a = mix(1.0, shows * (1.0 - u_dayFade), u_day) * u_vis;
    // the haze: low over the land, and across the body's own lower part
    a *= smoothstep(-0.5, u_hazeDeg, alt) * mix(1.0, smoothstep(-1.0, 0.1, rel), u_lowerFade);
    o_colour = vec4(lit * a, a);
}

#endif
