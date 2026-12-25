const test = require("node:test");
const assert = require("node:assert/strict");
const {experiment, validate, worldFor, runPolicy, scenarios, policies} = require("./engine.js");
const config = {seed: 71, trials: 8, steps: 71, scenario: "drift",
  selected: Object.keys(policies), baseline: "feedback"};

test("identical configuration reproduces the entire exported payload", () => {
  for (const scenario of Object.keys(scenarios)) {
    const input = {...config, scenario};
    assert.deepEqual(experiment(input), experiment(input));
  }
});
test("matched worlds and one recorded outcome per step independent of policy order", () => {
  const result = experiment(config);
  const reordered = experiment({...config, selected: [...config.selected].reverse()});
  for (const trial of result.trials) {
    const other = reordered.trials.find(r => r.seed === trial.seed);
    for (const policy of config.selected) {
      assert.deepEqual(trial.outcomes[policy], other.outcomes[policy]);
      assert.equal(trial.outcomes[policy].observations, config.steps);
    }
  }
  const first = result.trials[0], world = worldFor(first.seed, config.steps, config.scenario);
  for (const policy of config.selected) {
    first.outcomes[policy].trace.forEach((step, i) => {
      assert.equal(step.context, world.schedule[i].context);
      assert.equal(step.observed, world.schedule[i].rewards[["none","moderate","high"].indexOf(step.action)]);
      assert.equal(step.prediction_provenance, "imagined");
      assert.equal(step.observation_provenance, "simulated");
    });
  }
});
test("no hidden outcomes can influence first decision with the same public cues", () => {
  const world = worldFor(71, 71, "stationary");
  const altered = {...world, schedule: world.schedule.map(s => ({...s,rewards:s.rewards.map(r=>1-r)}))};
  for (const policy of config.selected) {
    assert.equal(runPolicy(world,policy,true).trace[0].action,runPolicy(altered,policy,true).trace[0].action);
  }
});
test("feedback-only baseline ignores even deliberately misleading cues", () => {
  const a = worldFor(71,71,"stationary");
  const b = {...a,cue:a.cue.map(r=>r.map(x=>1-x))};
  assert.deepEqual(runPolicy(a,"feedback",true),runPolicy(b,"feedback",true));
});
test("paired wins/losses/ties sum to trials and baseline has zero delta", () => {
  const result = experiment(config);
  assert.equal(result.summary.feedback.delta_vs_baseline,0);
  assert.equal(result.summary.feedback.ties,config.trials);
  for(const row of Object.values(result.summary)){
    assert.equal(row.wins+row.losses+row.ties,config.trials);
    assert.ok(row.mean_utility>=0 && row.mean_utility<=1);
  }
});
test("meaningful controls expose costs of exploration and misleading cues", () => {
  const base={...config,trials:100};
  const stationary=experiment({...base,scenario:"stationary"}).summary;
  const misleading=experiment({...base,scenario:"misleading"}).summary;
  assert.ok(stationary.fixed.mean_utility>stationary.feedback.mean_utility);
  assert.ok(misleading.prior.mean_utility<misleading.feedback.mean_utility);
  assert.ok(misleading.calibrated.mean_utility>misleading.prior.mean_utility);
});
test("invalid or oversized inputs are rejected", () => {
  for(const patch of [{trials:121},{trials:0},{steps:201},{seed:-1},{seed:4294967295},
    {scenario:"unknown"},{selected:["feedback"]},{selected:["feedback","feedback"]},{baseline:"invalid"}]){
    assert.throws(()=>validate({...config,...patch}));
  }
});
test("studio HTML contains all script controls, valid policy inputs and local assets", () => {
  const fs=require("node:fs"), path=require("node:path");
  const folder=__dirname, html=fs.readFileSync(path.join(folder,"index.html"),"utf8");
  const script=fs.readFileSync(path.join(folder,"studio.js"),"utf8");
  const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const m of script.matchAll(/\$\("([^"]+)"\)/g)) assert.ok(ids.includes(m[1]),m[1]);
  for(const p of Object.keys(policies)) assert.match(html,new RegExp('name="policy" value="'+p+'"'));
  for(const m of html.matchAll(/(?:src|href)="([^"]+\.(?:js|css|svg))"/g)) {
    assert.ok(fs.existsSync(path.resolve(folder,m[1])),m[1]);
  }
  const old=fs.readFileSync(path.join(folder,"../demo/index.html"),"utf8");
  assert.match(old,/href="\.\.\/lab\/"/);
});
