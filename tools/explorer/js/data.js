/* data.js -- loading an export, preparing people, the fields for filters / sorting / splitting, CSV.
   An export is one file in the shape of the spec's table_contract, written by `python3 -m polar table`
   or `python3 -m polar synth` (modules/polar). Nothing here repeats the lines, frame or key: they are read
   from the export. */
(function (root) {
  "use strict";
  const PX = (root.PX = root.PX || {});
  const DAY = 86400000;

  function isoOf(ms) { return new Date(ms).toISOString().replace(/\.\d{3}Z$/, "Z"); }
  function msOf(iso) { const t = Date.parse(iso); return isNaN(t) ? null : t; }
  function endOfDayIso(ms) { return isoOf(ms).slice(0, 10) + "T23:59:59Z"; }

  // parse a picked or dropped file: the JSON export, or a sample.js written with --js
  function parseText(text) {
    let t = text.trim();
    if (t[0] !== "{") {
      const i = t.indexOf("{"), j = t.lastIndexOf("}");
      if (i < 0 || j < 0) throw new Error("not an export: no JSON object found");
      t = t.slice(i, j + 1);
    }
    return JSON.parse(t);
  }

  // Read a picked or dropped file in pieces: a browser string holds about 512 MB, and a large export (5,000
  // people with the answers behind each line) is bigger than that. The file is read 16 MB at a time; the
  // top-level object is kept as text without its people, and each person is parsed alone as soon as its
  // closing brace arrives. The answers_behind lists in the file's takes are dropped as each person is read:
  // the page works them out from the answers with its own scorer (the Person tab), so none is lost.
  // onProgress(bytesRead, total). Resolves to {doc, dropped: number of answers_behind lists dropped}.
  const CHUNK = 16 * 1048576;
  function readFileChunked(file, onProgress) {
    const dec = new TextDecoder("utf-8");
    const top = [], people = [];
    let mode = "pre", depth = 0, inStr = false, esc = false;
    let keyBuf = "", keyStart = -1, lastKey = "", seg = 0, pStart = 0, pParts = [], dropped = 0;
    const takePerson = (text) => {
      const p = JSON.parse(text);
      (p.takes || []).forEach((t) => {
        Object.keys(t.lines || {}).forEach((id) => { if (t.lines[id] && t.lines[id].answers_behind) { delete t.lines[id].answers_behind; dropped++; } });
        Object.keys(t.views || {}).forEach((v) => Object.keys((t.views[v] || {}).lines || {}).forEach((id) => {
          const r = t.views[v].lines[id];
          if (r && r.answers_behind) { delete r.answers_behind; dropped++; }
        }));
      });
      people.push(p);
    };
    const scan = (t) => {
      const n = t.length;
      seg = 0; pStart = 0;
      if (keyStart >= 0) keyStart = 0;
      for (let i = 0; i < n; i++) {
        const c = t.charCodeAt(i);
        if (mode === "pre") {
          if (c === 123) { mode = "top"; depth = 1; seg = i; }
          continue;
        }
        if (mode === "post") continue;
        if (inStr) {
          if (esc) esc = false;
          else if (c === 92) esc = true;
          else if (c === 34) {
            inStr = false;
            if (keyStart >= 0) { keyBuf += t.slice(keyStart, i); lastKey = keyBuf; keyStart = -1; }
          }
          continue;
        }
        if (c === 34) {
          inStr = true;
          if (depth === 1 && mode === "top") { keyBuf = ""; keyStart = i + 1; }
        } else if (c === 123 || c === 91) {
          if (mode === "top" && depth === 1 && c === 91 && lastKey === "people") {
            top.push(t.slice(seg, i + 1));
            mode = "people";
          } else if (mode === "people" && depth === 2 && c === 123) {
            mode = "person"; pStart = i; pParts = [];
          }
          depth++;
        } else if (c === 125 || c === 93) {
          depth--;
          if (mode === "person" && depth === 2) {
            pParts.push(t.slice(pStart, i + 1));
            takePerson(pParts.join(""));
            pParts = [];
            mode = "people";
          } else if (mode === "people" && depth === 1) {
            mode = "top"; seg = i;
          } else if (mode === "top" && depth === 0) {
            top.push(t.slice(seg, i + 1));
            mode = "post";
          }
        }
      }
      if (mode === "top") top.push(t.slice(seg));
      else if (mode === "person") pParts.push(t.slice(pStart));
      if (keyStart >= 0) keyBuf += t.slice(keyStart);
    };
    return new Promise((resolve, reject) => {
      let off = 0;
      const next = () => {
        if (off >= file.size) {
          try {
            scan(dec.decode());
            if (mode === "pre") throw new Error("not an export: no JSON object found");
            if (mode !== "post") throw new Error("the file ends before its JSON object is closed (cut off?)");
            const doc = JSON.parse(top.join(""));
            if (Array.isArray(doc.people) && doc.people.length === 0) doc.people = people;
            resolve({ doc, dropped });
          } catch (e) { reject(e); }
          return;
        }
        const end = Math.min(file.size, off + CHUNK);
        file.slice(off, end).arrayBuffer().then((buf) => {
          try { scan(dec.decode(buf, { stream: true })); } catch (e) { reject(e); return; }
          off = end;
          if (onProgress) onProgress(off, file.size);
          setTimeout(next, 0);
        }, reject);
      };
      next();
    });
  }
  // a reading error in the owner's words: the browser's own message for a too-long string is not one
  function readError(e, file) {
    const m = String((e && e.message) || e);
    if (e instanceof RangeError || /string length|Invalid string|allocation|out of memory/i.test(m)) {
      return "file too large to read: " + file.name + " is " + Math.round(file.size / 1048576) + " MB and the browser ran out of room (" + m + ")";
    }
    return m;
  }

  function checkDoc(doc) {
    if (!doc || !doc.export || !doc.key || !doc.frame || !doc.rule || !Array.isArray(doc.people)) {
      throw new Error("not an explorer export: it needs export, key, frame, rule and people (python3 -m polar table)");
    }
    if (!String(doc.export.format || "").startsWith("matrixconformity-polar-table/")) {
      throw new Error("unknown export format: " + doc.export.format);
    }
  }

  // ---- people
  function prepPerson(model, p, idx) {
    const fin = {};
    (p.sessions || []).forEach((s) => { fin[s.session_id] = s.finished_at; });
    const rows = (p.answers || []).map((a) => ({
      k: a.exam + "|" + a.item, t: a.answered_at || a.at || "", fin: fin[a.session_id] || null,
      answer: a.answer, before_16: a.before_16, skipped: !!a.skipped, via: a.via || null, session_id: a.session_id,
      form: (a._meta && a._meta.form) || null,
    }));
    const ay = p.about_you || {};
    const fl = p.filters || {};
    const cover = fl.raadsr_cover || {};
    const lastVal = (k) => {
      let best = null;
      rows.forEach((r) => { if (r.k === k && !r.skipped && r.answer !== null && r.answer !== undefined && (!best || r.t >= best.t)) best = r; });
      return best ? best.answer : null;
    };
    const birthMs = ay.birth_date ? msOf(ay.birth_date.slice(0, 10) + "T00:00:00Z") : null;
    const fins = (p.sessions || []).map((s) => msOf(s.finished_at)).filter((v) => v !== null).sort((a, b) => a - b);
    const own = lastVal("anima_animus|presentation");
    return {
      i: idx, raw: p, id: p.person_id, star: p.star_id, generated: !!p.generated,
      about: ay, filters: fl, cover, rows,
      birthMs, birthDate: ay.birth_date || null,
      birthTimeState: ay.birth_time ? (ay.birth_time_uncertainty ? "given, uncertain (" + ay.birth_time_uncertainty + ")" : "given") : "not given",
      place: ay.birth_place ? ay.birth_place.name || (ay.birth_place.lat + ", " + ay.birth_place.lon) : null,
      ownPresentation: own === "unknown" ? null : own,
      firstMs: fins.length ? fins[0] : null,
      takes: (p.takes || []).filter((t) => t.kind !== "now"),
      takeMs: (p.takes || []).filter((t) => t.kind !== "now").map((t) => msOf(t.as_of)),
      cur: null,           // the score at the page's as-of
      cache: {},           // trails per as-of
    };
  }

  // Resolution T7: a real person's line positions are the gathered ones of the take in force at iso (their own descent, with
  // Da'at's gates; the export's `gathered`). The page's scorer keeps the rest: the answers behind, the sphere and the views.
  // A line the gather made none of is not placed. Generated people have no gather and are scored here as before.
  const NONE = { placed: false, position: null, answered: 0, shown: 0, coverage: 0, sd: null, half_width: null, confidence: 0, one_sided: false };
  function withGathered(raw, sc, iso) {
    let g = null;
    (raw.takes || []).forEach((t) => { if (t.gathered && msOf(t.as_of) <= msOf(iso)) g = t.gathered; });
    if (!g || raw.generated) return sc;
    const lines = {};
    Object.keys(sc.lines).forEach((id) => { lines[id] = Object.assign({}, sc.lines[id], g[id] || NONE); });
    return Object.assign({}, sc, { lines });
  }

  function age(birthMs, atMs) { return birthMs === null ? null : Math.round(((atMs - birthMs) / DAY / 365.2425) * 100) / 100; }

  // ---- birth place region from latitude and longitude alone (the export carries no country): coarse boxes
  // drawn for this page, first match wins. Places near a border can land in the neighbouring region; the
  // filter's label says so. Iran and Turkey are counted in the Middle East.
  function region(lat, lon) {
    const inb = (a0, a1, o0, o1) => lat >= a0 && lat <= a1 && lon >= o0 && lon <= o1;
    if ((lat <= -10 && lon >= 110) || ((lon >= 165 || lon <= -150) && lat < 30 && lat > -50)) return "Oceania";
    if (lon >= -170 && lon <= -30) {
      // the Mexico - United States border as a few straight pieces; elsewhere 25 N
      const B = [[-117, 32.5], [-111, 31.3], [-106.5, 31.8], [-101.5, 29.5], [-97.2, 25.9]];
      let edge = 25;
      if (lon >= -117 && lon <= -97.2) {
        for (let k = 0; k < B.length - 1; k++) {
          if (lon >= B[k][0] && lon <= B[k + 1][0]) { edge = B[k][1] + (B[k + 1][1] - B[k][1]) * (lon - B[k][0]) / (B[k + 1][0] - B[k][0]); break; }
        }
      }
      return lat > edge ? "Northern America" : "Latin America and the Caribbean";
    }
    // the Red Sea as a line from (30 N, 32.5 E) to (12.5 N, 43.3 E): Africa to its west
    const redSea = lat >= 12 && lat <= 30 && lon < 32.5 + (30 - lat) * (10.8 / 17.5);
    const africa = inb(-36, 37.3, -18, 52) && (lat < 12 || lat > 30 ? lon < 34.2 || lat < 12 : redSea) &&
      !(lat > 34 && lon >= 19 && lon <= 30) && !(lat > 34.4 && lon > 32) && !(lat > 36 && lon >= -10 && lon <= -1);
    if (africa) return "Africa";
    if (inb(36, 72, -25, 60) && !(lat < 42.2 && lon >= 26) && !(lat < 47 && lon >= 40)) return "Europe";
    if (inb(34, 72, -25, 26) || (lat > 30 && lat <= 37.3 && lon >= 19 && lon <= 26)) return "Europe";
    if (inb(12, 47, 26, 63) && (lat <= 42.2 || lon >= 40)) return "Middle East";
    if (inb(5, 37, 60, 98)) return "South Asia";
    if (inb(-11, 24, 92, 141)) return "Southeast Asia";
    if (inb(35, 56, 46, 88) && lat < 52) return "Central Asia";
    if (inb(18, 55, 73, 150)) return "East Asia";
    if (lat >= 45 && lon >= 40) return "North Asia";
    return "other (outside the boxes)";
  }

  // ---- fields: categorical (filter chips, split, shape) and numeric (ranges, sort)
  function catFields() {
    const c = (id, label, get) => ({ id, label, kind: "cat", get });
    return [
      c("sex_at_birth", "Sex at birth", (p) => p.about.sex_at_birth || "unknown"),
      c("gender_identity", "Gender identity", (p) => p.about.gender_identity || "unknown"),
      c("orientation", "Orientation", (p) => p.filters.orientation || "not given"),
      c("sex_now", "Sex now", (p) => p.filters.sex_now || "not given"),
      c("birth_time", "Birth time", (p) => p.birthTimeState.replace(/ \(.*\)$/, "")),
      c("birth_place", "Birth place", (p) => p.place || "not given"),
      c("birth_hemisphere", "Birth place: hemispheres", (p) => {
        const bp = p.about.birth_place;
        if (!bp || typeof bp.lat !== "number" || typeof bp.lon !== "number") return "not given";
        return (bp.lat >= 0 ? "north" : "south") + ", " + (bp.lon >= 0 ? "east" : "west");
      }),
      c("birth_region", "Birth place: region (coarse, from lat/lon)", (p) => {
        const bp = p.about.birth_place;
        if (!bp || typeof bp.lat !== "number" || typeof bp.lon !== "number") return "not given";
        return region(bp.lat, bp.lon);
      }),
      c("birth_decade", "Birth decade", (p) => (p.birthDate ? p.birthDate.slice(0, 3) + "0s" : "not given")),
      c("marital_status", "RAADS-R cover: marital status", (p) => p.cover.marital_status || "not given"),
      c("children", "RAADS-R cover: children", (p) => p.cover.children || "not given"),
      c("drivers_license", "RAADS-R cover: driver's licence", (p) => p.cover.drivers_license || "not given"),
      c("education", "RAADS-R cover: education", (p) => p.cover.education || "not given"),
      c("prior_diagnoses", "RAADS-R cover: prior diagnoses", (p) => p.cover.prior_diagnoses || "not given"),
      c("speech_onset", "RAADS-R cover: speech onset", (p) => p.cover.speech_onset || "not given"),
    ];
  }

  function toCSV(rows) {
    const esc = (v) => {
      if (v === null || v === undefined) return "";
      const s = String(v);
      return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    };
    return rows.map((r) => r.map(esc).join(",")).join("\n") + "\n";
  }

  // ISO week id YYYY-Www of a time
  function isoWeek(ms) {
    const d = new Date(ms);
    const t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
    const day = (new Date(t).getUTCDay() + 6) % 7;
    const th = t + (3 - day) * DAY;  // the Thursday of the week names its year
    const y = new Date(th).getUTCFullYear();
    const w = 1 + Math.floor((th - Date.UTC(y, 0, 1)) / (7 * DAY));
    return y + "-W" + String(w).padStart(2, "0");
  }

  PX.data = { DAY, isoOf, msOf, endOfDayIso, parseText, readFileChunked, readError, checkDoc, prepPerson, withGathered, age, catFields, toCSV, isoWeek };
})(window);
