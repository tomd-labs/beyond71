/* Beyond71 symbolic decision lab — independent, deterministic browser port. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Beyond71 = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const states = ["resource_needed", "resource_sufficient"];
  const actions = ["high_exposure", "moderate_exposure", "no_exposure"];
  const parameters = {
    resource_needed: [[.25, .55], [.43, .08], [0, 0]],
    resource_sufficient: [[.05, .55], [.05, .16], [0, 0]]
  };
  const round = value => Number(value.toFixed(5));
  const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
  const clamp = value => Math.max(0, Math.min(1, value));

  // Mulberry32 is a small reproducible pseudorandom generator. The browser
  // demo has its own stream, not Python's Mersenne Twister sequence.
  function seeded(seed) {
    let state = seed >>> 0;
    return function () {
      state = (state + 0x6D2B79F5) >>> 0;
      let t = Math.imul(state ^ state >>> 15, 1 | state);
      t ^= t + Math.imul(t ^ t >>> 7, 61 | t);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  class Lab {
    constructor(seed = 71) {
      if (!Number.isSafeInteger(seed) || seed < 0 || seed > 4294967295) throw new Error("Use a whole-number seed from 0 to 4,294,967,295.");
      this.seed = seed;
      this.rng = seeded(seed);
      this.events = [];
      this.memory = Object.fromEntries(states.map(state => [state, []]));
      this.recorded = 0;
      this.window = 60;
      this.exploration = .2;
    }

    alternatives(state) {
      if (!states.includes(state)) throw new Error("Unknown context.");
      const samples = this.memory[state];
      return actions.map(action => {
        const records = samples.filter(record => record.action === action);
        const n = records.length;
        const utility = n ? mean(records.map(r => r.feedback.utility)) : .5;
        const uncertainty = n ? Math.sqrt(Math.log(samples.length + 2) / n) : .5;
        return {
          action,
          observations: n,
          expected_outcome: {
            benefit: n ? round(mean(records.map(r => r.feedback.benefit))) : null,
            hazard: n ? round(mean(records.map(r => r.feedback.hazard))) : null,
            utility: round(utility)
          },
          uncertainty: round(uncertainty),
          score: round(utility + this.exploration * uncertainty)
        };
      });
    }

    recommendation(state) {
      const alternatives = this.alternatives(state);
      const untested = alternatives.filter(option => option.observations === 0);
      const candidates = untested.length ? untested : alternatives;
      return candidates.reduce((best, option) => option.score > best.score ? option : best).action;
    }

    imagine(state, action) {
      if (!actions.includes(action)) throw new Error("Unknown action.");
      const alternatives = this.alternatives(state).map(({score, ...item}) => item);
      const event = {
        event_id: "hypothesis-" + (this.events.length + 1),
        kind: "imagined",
        situation: {context: state, attributes: {}},
        alternatives,
        action,
        observed_feedback: null,
        provenance: {source: "agent_hypothesis", reference: "browser-demo:seed=" + this.seed + ":step=" + (this.recorded + 1), verification: "hypothesis"},
        parent_hypothesis_id: null
      };
      this.events.push(event);
      return event;
    }

    test(hypothesisId) {
      const hypothesis = this.events.find(event => event.event_id === hypothesisId && event.kind === "imagined");
      if (!hypothesis) throw new Error("Choose a hypothesis first.");
      if (this.events.some(event => event.parent_hypothesis_id === hypothesisId)) throw new Error("This hypothesis already has recorded feedback.");
      const state = hypothesis.situation.context, action = hypothesis.action;
      // Only execution returns observed values; the policy never reads the
      // synthetic hidden table while generating alternative scores.
      const [rawBenefit, rawHazard] = parameters[state][actions.indexOf(action)];
      const benefit = rawBenefit ? Math.max(0, rawBenefit + (this.rng() * .05 - .025)) : 0;
      const hazard = rawHazard ? Math.max(0, rawHazard + (this.rng() * .05 - .025)) : 0;
      const feedback = {benefit: round(benefit), hazard: round(hazard), utility: round(clamp(.5 + benefit - hazard))};
      this.recorded += 1;
      const alternatives = this.alternatives(state).map(({score, ...item}) => item);
      const event = {
        event_id: "simulation-" + (this.events.length + 1),
        kind: "simulated",
        situation: {context: state, attributes: {}},
        alternatives,
        action,
        observed_feedback: feedback,
        provenance: {source: "executed_simulation", reference: "browser-demo:seed=" + this.seed + ":step=" + this.recorded, verification: "recorded"},
        parent_hypothesis_id: hypothesisId
      };
      this.events.push(event);
      this.memory[state].push({action, feedback});
      if (this.memory[state].length > this.window) this.memory[state].shift();
      return event;
    }

    run(count) {
      if (!Number.isSafeInteger(count) || count < 1 || count > 160) throw new Error("Invalid run length.");
      let latest;
      for (let i = 0; i < count; i++) {
        const state = states[this.recorded % states.length];
        const hypothesis = this.imagine(state, this.recommendation(state));
        latest = this.test(hypothesis.event_id);
      }
      return latest;
    }

    counts() {
      const imagined = this.events.filter(event => event.kind === "imagined").length;
      return {imagined, recorded: this.recorded, untested: imagined - this.recorded};
    }

    document() {
      return JSON.parse(JSON.stringify({schema_version: "1.0.0", events: this.events}));
    }
  }

  return {Lab, states, actions};
});
