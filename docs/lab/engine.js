/* Beyond71 Experiment Studio. A separate deterministic browser study. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Beyond71Studio = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const scenarios = {
    stationary: "Stationary · informative cues",
    drift: "Hidden shift · initially informative cues",
    noisy: "Stationary · independent cues",
    misleading: "Stationary · reversed cues"
  };
  const policies = {
    fixed: "Fixed cue rule",
    feedback: "Feedback only",
    prior: "Imagination · fixed prior",
    calibrated: "Imagination · adaptive prior"
  };
  const actions = ["none", "moderate", "high"];
  const means = [[.48, .82, .28], [.81, .51, .20]];
  const clamp = x => Math.max(0, Math.min(1, x));
  const avg = xs => xs.reduce((sum, x) => sum + x, 0) / xs.length;

  function rngFor(seed) {
    let state = seed >>> 0;
    return () => {
      state = (state + 0x6D2B79F5) >>> 0;
      let t = Math.imul(state ^ state >>> 15, 1 | state);
      t ^= t + Math.imul(t ^ t >>> 7, 61 | t);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function validate(config) {
    const {seed, trials, steps, scenario, selected, baseline} = config;
    if (!Number.isInteger(seed) || seed < 0 || seed > 4294967295 - (trials - 1)) throw Error("Enter a nonnegative whole-number seed that fits the trial range.");
    if (!Number.isInteger(trials) || trials < 1 || trials > 120) throw Error("Choose 1–120 trials.");
    if (!Number.isInteger(steps) || steps < 12 || steps > 200) throw Error("Choose 12–200 steps.");
    if (!Object.hasOwn(scenarios, scenario)) throw Error("Unknown scenario.");
    if (!Array.isArray(selected) || selected.length < 2 || new Set(selected).size !== selected.length ||
        selected.some(p => !Object.hasOwn(policies, p))) throw Error("Select at least two distinct policies.");
    if (!selected.includes(baseline)) throw Error("Select a baseline that participates in the experiment.");
    return {seed, trials, steps, scenario, selected: [...selected], baseline};
  }
  function worldFor(seed, steps, scenario) {
    const rng = rngFor(seed);
    const cue = means.map(row => row.map(m => scenario === "noisy" ? rng() :
      clamp((scenario === "misleading" ? 1 - m : m) + (rng() - .5) * .18)));
    const schedule = Array.from({length: steps}, (_, step) => {
      const context = rng() < .55 ? 0 : 1;
      const changed = scenario === "drift" && step >= Math.floor(steps / 2);
      const rewards = means[context].map((m, index, row) => {
        const expected = changed ? row[(index + 1) % actions.length] : m;
        return clamp(expected + (rng() - .5) * .40);
      });
      return {context, rewards};
    });
    return {cue, schedule};
  }
  function scoreFor(seen, cue, weight) {
    const n = seen.length;
    const expected = (seen.reduce((s, x) => s + x, 0) + .5 + weight * cue) / (n + 1 + weight);
    return {expected, uncertainty: 1 / Math.sqrt(n + 1)};
  }
  function choose(policy, context, cue, memory, weight) {
    const scores = actions.map((_, i) => {
      if (policy === "fixed") return {expected: cue[context][i], score: cue[context][i]};
      const info = scoreFor(memory[context][i], cue[context][i], weight);
      return {...info, score: info.expected + .32 * info.uncertainty};
    });
    return scores.reduce((best, current, i) => current.score > scores[best].score ? i : best, 0);
  }
  function runPolicy(world, policy, trace = false) {
    const memory = Array.from({length: 2}, () => actions.map(() => []));
    let priorError = .25, neutralError = .25;
    const history = [], values = [], losses = [];
    let first = 0, second = 0;
    world.schedule.forEach(({context, rewards}, step) => {
      // All policy inputs are public cues, current context, and earlier feedback.
      const weight = policy === "feedback" ? 0 : policy === "calibrated" ?
        Math.max(0, Math.min(3, 5 * neutralError / (neutralError + priorError) - 1)) : 3;
      const selected = choose(policy, context, world.cue, memory, weight);
      const samples = memory[context][selected];
      const cue = world.cue[context][selected];
      const neutral = scoreFor(samples, cue, 0).expected;
      const prior = scoreFor(samples, cue, 3).expected;
      const prediction = policy === "fixed" ? cue : scoreFor(samples, cue, weight).expected;
      // Only this chosen outcome is revealed to the policy.
      const observed = rewards[selected];
      values.push(observed);
      losses.push((prediction - observed) ** 2);
      if (step < Math.floor(world.schedule.length / 2)) first += observed; else second += observed;
      priorError = .8 * priorError + .2 * Math.abs(prior - observed);
      neutralError = .8 * neutralError + .2 * Math.abs(neutral - observed);
      samples.push(observed);
      if (samples.length > 12) samples.shift();
      if (trace) history.push({step, context, action: actions[selected], prediction, prediction_provenance: "imagined",
                               observed, observation_provenance: "simulated", prior_weight: weight});
    });
    const split = Math.floor(values.length / 2);
    return {mean_utility: avg(values), first_half: first / split,
      second_half: second / (values.length - split), mean_squared_prediction_error: avg(losses),
      observations: values.length, ...(trace ? {trace: history} : {})};
  }
  function experiment(input) {
    const config = validate(input);
    const rows = Array.from({length: config.trials}, (_, i) => {
      const seed = config.seed + i;
      const world = worldFor(seed, config.steps, config.scenario);
      return {seed, outcomes: Object.fromEntries(config.selected.map(p => [p, runPolicy(world, p, i === 0)]))};
    });
    const summary = Object.fromEntries(config.selected.map(policy => {
      const outcomes = rows.map(r => r.outcomes[policy]);
      const differences = rows.map(r => r.outcomes[policy].mean_utility - r.outcomes[config.baseline].mean_utility);
      return [policy, {
        mean_utility: avg(outcomes.map(r => r.mean_utility)),
        first_half: avg(outcomes.map(r => r.first_half)),
        second_half: avg(outcomes.map(r => r.second_half)),
        mean_squared_prediction_error: avg(outcomes.map(r => r.mean_squared_prediction_error)),
        delta_vs_baseline: avg(differences),
        wins: differences.filter(d => d > 1e-12).length,
        losses: differences.filter(d => d < -1e-12).length,
        ties: differences.filter(d => Math.abs(d) <= 1e-12).length
      }];
    }));
    return {schema: "beyond71-browser-studio-v1", configuration: config,
      scope: "synthetic browser benchmark; distinct from published Python experiments",
      summary, trials: rows};
  }
  return {experiment, validate, worldFor, runPolicy, scenarios, policies};
});
