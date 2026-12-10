// metal_sheen.glsl -- planetary metal sheen for the "Texture of the Soul" visualizer.
// GLSL ES 3.00 (WebGL2). Include into a fragment shader after `#version 300 es` and a
// `precision highp float;` line. Design: docs/visualizer/metals.md. Parameters: maps/metals.json.
//
// Metal index order is the Chaldean order of the Splendor Solis flasks:
//   0 lead (Saturn)  1 tin (Jupiter)  2 iron (Mars)  3 gold (Sun)
//   4 copper (Venus) 5 quicksilver (Mercury)  6 silver (Moon)
// The order matters: it is the order of the coverage intervals, so with metal.band_mix > 0
// lead settles into concave regions and silver / quicksilver run to the sharpest convex edges.

#define METAL_COUNT 7
#define METAL_PI 3.14159265

struct MetalMaterial {
    vec3  f0;          // polished base reflectance, linear RGB
    vec3  f82;         // F82 edge tint (multiplier on Schlick at ~82 deg)
    float rough;       // polished perceptual roughness
    float roughT;      // fully tarnished perceptual roughness
    float aniso;       // anisotropy 0..1 (0 = isotropic)
    float anisoAngle;  // grain rotation in radians (pi/2 when the planet is retrograde)
    vec3  tarnishA;    // film reflectance, early tarnish, linear RGB
    vec3  tarnishB;    // film reflectance, late tarnish, linear RGB
    float tarnish;     // metal.tarnish.<m>, 0 polished .. 1 fully tarnished
    float weight;      // metal.weight.<m>, the seven weights sum to 1
};

struct MetalGlobals {
    float intensity;     // metal.intensity
    float rimPower;      // metal.rim_power
    float rimFloor;      // metal.rim_floor
    float edgeGain;      // metal.edge_gain
    float envGain;       // metal.env_gain
    float coverage;      // metal.coverage (how much of the body the sheen takes over)
    float bandMix;       // metal.band_mix (0 pure cell regions, 1 pure curvature bands)
    float bandSoft;      // metal.band_soft (half-width of the soft interval edges, in u)
    float cellScale;     // metal.cell_scale (cells per object-space unit)
    float cellBlend;     // metal.cell_blend (border blend width, in cell units)
    float drift;         // metal.drift (cell-field scroll, object units per second)
    float clarity;       // metal.clarity_input, 0..1, read from the clarity map
    float smoke;         // metal.smoke (Rahu), 0..1
    float fleck;         // metal.fleck (Ketu), 0..1
    float fleckScale;    // metal.fleck_scale (glint cells per object unit)
};

// ---------------------------------------------------------------- hashing

uvec3 metalPcg3d(uvec3 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return v;
}

vec3 metalHash3(ivec3 c) {
    return vec3(metalPcg3d(uvec3(c))) * (1.0 / 4294967295.0);
}

// Nearest and second-nearest jittered cell: returns (F1, F2) distances and the two cells' hashes.
void metalCells(vec3 p, out vec2 dist, out float h1, out float h2) {
    ivec3 base = ivec3(floor(p));
    vec3  f = fract(p);
    float d1 = 1e9, d2 = 1e9;
    h1 = 0.0; h2 = 0.0;
    for (int z = -1; z <= 1; ++z)
    for (int y = -1; y <= 1; ++y)
    for (int x = -1; x <= 1; ++x) {
        ivec3 o = ivec3(x, y, z);
        vec3  r = metalHash3(base + o);
        vec3  d = vec3(o) + r * 0.8 + 0.1 - f;
        float dd = dot(d, d);
        float h = fract(r.x * 7.31 + r.y * 3.17 + r.z * 1.13);
        if (dd < d1)      { d2 = d1; h2 = h1; d1 = dd; h1 = h; }
        else if (dd < d2) { d2 = dd; h2 = h; }
    }
    dist = sqrt(vec2(d1, d2));
}

// ---------------------------------------------------------------- geometry helpers

// Signed curvature from screen-space derivatives of a world-space normal and position.
// Positive on convex surfaces (a sphere of radius r gives 1/r). Returns a value in (-1, 1).
float metalCurvature(vec3 N, vec3 P, float scale) {
    vec3 dNx = dFdx(N), dNy = dFdy(N);
    vec3 dPx = dFdx(P), dPy = dFdy(P);
    float kx = dot(dNx, dPx) / max(dot(dPx, dPx), 1e-10);
    float ky = dot(dNy, dPy) / max(dot(dPy, dPy), 1e-10);
    float k = 0.5 * (kx + ky) * scale;
    return k / (1.0 + abs(k));
}

// Edge factor: how sharply the normal turns per pixel. 0 on flat areas, 1 on creases and silhouettes.
float metalEdge(vec3 N, float scale) {
    return clamp(length(fwidth(N)) * scale, 0.0, 1.0);
}

// ---------------------------------------------------------------- BRDF pieces

// Schlick Fresnel with the F82-tint correction (Hoffman; OpenPBR): F(mu) = Schlick(mu) - a mu (1-mu)^6,
// a chosen so that F at mu = 1/7 (about 82 deg) equals f82 * Schlick there.
vec3 metalFresnelF82(vec3 f0, vec3 f82, float mu) {
    const float MB = 1.0 / 7.0;
    const float OMB = 1.0 - MB;
    float omb5 = OMB * OMB * OMB * OMB * OMB;
    vec3 fsBar = f0 + (1.0 - f0) * omb5;
    vec3 a = fsBar * (1.0 - f82) / (MB * omb5 * OMB);
    float om = 1.0 - mu;
    float om5 = om * om * om * om * om;
    vec3 fs = f0 + (1.0 - f0) * om5;
    return clamp(fs - a * mu * om5 * om, 0.0, 1.0);
}

// Anisotropic GGX D times height-correlated Smith visibility.
float metalSpecDV(vec3 N, vec3 T, vec3 B, vec3 V, vec3 L, vec3 H, float ax, float ay) {
    float NoV = max(dot(N, V), 1e-4);
    float NoL = max(dot(N, L), 0.0);
    float NoH = max(dot(N, H), 0.0);
    float ToH = dot(T, H), BoH = dot(B, H);
    float ToV = dot(T, V), BoV = dot(B, V);
    float ToL = dot(T, L), BoL = dot(B, L);
    float a2 = ax * ay;
    vec3  v = vec3(ay * ToH, ax * BoH, a2 * NoH);
    float w2 = a2 / dot(v, v);
    float D = a2 * w2 * w2 / METAL_PI;
    float lv = NoL * length(vec3(ax * ToV, ay * BoV, NoV));
    float ll = NoV * length(vec3(ax * ToL, ay * BoL, NoL));
    float Vis = 0.5 / max(lv + ll, 1e-5);
    return D * Vis;
}

// Coverage of each metal at selection value u: soft intervals laid end to end in index order,
// widths equal to the weights. The coverages telescope, so they sum to 1 for any u.
void metalCoverage(float u, float soft, MetalMaterial m[METAL_COUNT], out float c[METAL_COUNT]) {
    float lo = 0.0;
    float sLo = 1.0;
    for (int i = 0; i < METAL_COUNT; ++i) {
        float hi = (i == METAL_COUNT - 1) ? 1.0 : lo + m[i].weight;
        float sHi = (i == METAL_COUNT - 1) ? 0.0 : smoothstep(hi - soft, hi + soft, u);
        c[i] = max(sLo - sHi, 0.0);
        sLo = sHi;
        lo = hi;
    }
}

// ---------------------------------------------------------------- the sheen

// N, T: world-space unit normal and tangent (T need not be orthogonal to N).
// V: unit direction to the eye. L: unit direction to the light. lightRadiance: light colour * intensity.
// envRim: sky radiance seen at grazing angles (from the sky map), added as a rim reflection.
// pObj: object-space position (keeps the metal regions fixed to the body as it moves).
// curvature: signed, -1 concave .. 1 convex (metalCurvature or a baked attribute).
// edge: 0..1 crease / silhouette factor (metalEdge or a baked attribute).
// time: seconds. bodyAtten: multiply the body's radiance by this before adding the result.
vec3 metalSheen(vec3 N, vec3 T, vec3 V, vec3 L, vec3 lightRadiance, vec3 envRim,
                vec3 pObj, float curvature, float edge, float time,
                MetalMaterial m[METAL_COUNT], MetalGlobals g, out float bodyAtten)
{
    float NoV = clamp(dot(N, V), 1e-4, 1.0);
    float NoL = max(dot(N, L), 0.0);
    vec3  H = normalize(V + L);
    float VoH = clamp(dot(V, H), 0.0, 1.0);

    // Where the sheen shows: grazing rim, creases and silhouettes, with a faint floor on open faces.
    float rim = pow(1.0 - NoV, g.rimPower);
    float mask = g.rimFloor + (1.0 - g.rimFloor) * max(rim, clamp(edge * g.edgeGain, 0.0, 1.0));

    // Which metal is where: two nearest cells, each picks a selection value u mixed with curvature rank.
    vec3 pc = pObj * g.cellScale + vec3(0.0, g.drift * g.cellScale * time, 0.0);
    vec2 dist; float h1, h2;
    metalCells(pc, dist, h1, h2);
    float rank = 0.5 + 0.5 * curvature;
    float u1 = mix(h1, rank, g.bandMix);
    float u2 = mix(h2, rank, g.bandMix);
    float c1[METAL_COUNT], c2[METAL_COUNT];
    metalCoverage(u1, g.bandSoft, m, c1);
    metalCoverage(u2, g.bandSoft, m, c2);
    float border = 0.5 * (1.0 - smoothstep(0.0, g.cellBlend, dist.y - dist.x));

    // Ketu: the sheen breaks into sparse glints.
    vec2 fd; float fh, fh2;
    metalCells(pObj * g.fleckScale, fd, fh, fh2);
    float keep = step(g.fleck * 0.85, fh);
    float fleckMask = mix(1.0, keep * (1.0 + 1.5 * g.fleck), g.fleck);

    // Rahu: a smoky thin film, dark with tempering colours that shift with view angle.
    vec3 film = 0.5 + 0.5 * cos(METAL_PI * 2.0 * (2.5 * NoV + vec3(0.0, 0.33, 0.67)));
    vec3 smokeTint = mix(vec3(1.0), 0.35 * film + 0.1, g.smoke);

    // Clarity sharpens the lobes: low clarity widens every metal's highlight by up to 1.6x.
    float roughScale = mix(1.6, 1.0, clamp(g.clarity, 0.0, 1.0));

    vec3 Tn = normalize(T - N * dot(N, T));
    vec3 Bn = cross(N, Tn);

    vec3 radiance = vec3(0.0);
    float taken = 0.0;
    for (int i = 0; i < METAL_COUNT; ++i) {
        float c = mix(c1[i], c2[i], border);
        if (c < 1e-3) continue;

        float t = clamp(m[i].tarnish, 0.0, 1.0);
        vec3 film_ = mix(m[i].tarnishA, m[i].tarnishB, smoothstep(0.35, 1.0, t));
        vec3 f0 = mix(m[i].f0, film_, t);
        vec3 f82 = mix(m[i].f82, vec3(1.0), t);
        float r = clamp(mix(m[i].rough, m[i].roughT, t) * roughScale, 0.02, 1.0);
        float alpha = r * r;
        float an = m[i].aniso * (1.0 - t);
        float ax = max(alpha * (1.0 + an), 1e-3);
        float ay = max(alpha * (1.0 - an), 1e-3);
        float ca = cos(m[i].anisoAngle), sa = sin(m[i].anisoAngle);
        vec3 Ti = ca * Tn + sa * Bn;
        vec3 Bi = cross(N, Ti);

        vec3 F = metalFresnelF82(f0, f82, VoH);
        vec3 spec = F * metalSpecDV(N, Ti, Bi, V, L, H, ax, ay) * NoL * lightRadiance;
        vec3 Fv = metalFresnelF82(f0, f82, NoV);
        vec3 env = Fv * envRim * g.envGain * (1.0 - r);

        radiance += c * (spec + env);
        taken += c * dot(Fv, vec3(0.2126, 0.7152, 0.0722));
    }

    float amount = mask * g.intensity;
    bodyAtten = 1.0 - clamp(taken * mask * g.coverage, 0.0, 1.0);
    return radiance * amount * fleckMask * smokeTint;
}
