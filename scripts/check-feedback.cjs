"use strict";
// Synthetic QA fixtures only; this is not a production telemetry API.
const prefs = ["reduceMotion", "haptics", "sound", "quiet", "foreground"];
const channels = ["visual", "accessible", "motion", "haptic", "sound"];
const results = ["succeeded", "failed", "cancelled", "noop"];
function requireThat(condition, message) {
  if (!condition) throw new Error(message);
}
function fields(value, keys) {
  return value !== null && typeof value === "object" && !Array.isArray(value) &&
    Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k));
}
function bools(value, keys) {
  return fields(value, keys) && keys.every(k => typeof value[k] === "boolean");
}
function validate(trace) {
  requireThat(fields(trace, ["schemaVersion", "preferences", "events"]) && trace.schemaVersion === 1, "invalid trace schema");
  let p = trace.preferences;
  requireThat(bools(p, prefs), "invalid preferences");
  requireThat(Array.isArray(trace.events) && trace.events.length > 0 && trace.events.length <= 1000, "invalid event list");
  const actions = new Map();
  for (const e of trace.events) {
    requireThat(e && typeof e === "object" && !Array.isArray(e), "invalid event");
    if (e.kind === "preferences") {
      requireThat(fields(e, ["kind", "values"]) && bools(e.values, prefs), "invalid preference change");
      p = e.values;
      continue;
    }
    requireThat(typeof e.id === "string" && /^fixture-[1-9][0-9]{0,5}$/.test(e.id), "synthetic fixture ID required");
    if (e.kind === "begin") {
      requireThat(fields(e, ["kind", "id"]) && !actions.has(e.id), "duplicate or invalid begin");
      actions.set(e.id, { outcome: null, feedback: false });
      continue;
    }
    const state = actions.get(e.id);
    requireThat(state, "event without begin");
    if (e.kind === "terminal") {
      requireThat(fields(e, ["kind", "id", "outcome"]) && results.includes(e.outcome) && state.outcome === null, "invalid or duplicate terminal");
      state.outcome = e.outcome;
    } else if (e.kind === "feedback") {
      requireThat(fields(e, ["kind", "id", "outcome", ...channels]) && channels.every(k => typeof e[k] === "boolean"), "invalid feedback fields");
      requireThat(state.outcome && !state.feedback && e.outcome === state.outcome, "feedback before completion, duplicate or mismatch");
      requireThat(e.visual && e.accessible, "result needs visible and accessible state");
      requireThat(!(e.motion && (p.reduceMotion || p.quiet || !p.foreground)), "decorative motion suppressed");
      requireThat(!(e.haptic && (!p.haptics || p.quiet || !p.foreground)), "haptic suppressed");
      requireThat(!(e.sound && (!p.sound || p.quiet || !p.foreground)), "sound suppressed");
      requireThat(e.outcome === "succeeded" || ![e.motion, e.haptic, e.sound].some(Boolean), "non-success completion must use static status");
      state.feedback = true;
    } else throw new Error("unknown event kind");
  }
  requireThat(actions.size && [...actions.values()].every(a => a.outcome && a.feedback), "incomplete fixture task");
  return true;
}
module.exports = { validate };
