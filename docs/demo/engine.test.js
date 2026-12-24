"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const {Lab, states, actions} = require("./engine.js");

test("imagining does not create recorded evidence or change estimates", () => {
  const lab = new Lab(71);
  const before = lab.alternatives(states[0]);
  const imagined = lab.imagine(states[0], actions[0]);
  assert.equal(imagined.observed_feedback, null);
  assert.deepEqual(lab.counts(), {imagined: 1, recorded: 0, untested: 1});
  assert.deepEqual(lab.alternatives(states[0]), before);
  assert.equal(before[0].expected_outcome.benefit, null);
});

test("executing updates only chosen context/action and links hypothesis", () => {
  const lab = new Lab(71);
  const imagined = lab.imagine(states[0], actions[1]);
  const simulated = lab.test(imagined.event_id);
  assert.equal(simulated.parent_hypothesis_id, imagined.event_id);
  assert.equal(simulated.kind, "simulated");
  assert.equal(lab.alternatives(states[0])[1].observations, 1);
  assert.equal(lab.alternatives(states[0])[0].observations, 0);
  assert.equal(lab.alternatives(states[1])[1].observations, 0);
  assert.throws(() => lab.test(imagined.event_id), /already/);
});

test("same seed and sequence produce exact same versioned document", () => {
  const first = new Lab(71), second = new Lab(71), different = new Lab(72);
  for (const lab of [first, second, different]) lab.run(24);
  assert.deepEqual(first.document(), second.document());
  assert.notDeepEqual(first.document(), different.document());
  assert.equal(first.document().schema_version, "1.0.0");
});

test("policy learns context-dependent recommendations across seeds", () => {
  for (const seed of [1, 71, 123]) {
    const lab = new Lab(seed);
    lab.run(160);
    assert.equal(lab.recommendation(states[0]), actions[1]);
    assert.equal(lab.recommendation(states[1]), actions[2]);
    assert.ok(lab.alternatives(states[0])[1].expected_outcome.utility > lab.alternatives(states[1])[1].expected_outcome.utility);
  }
});

test("memory is bounded by context and invalid operations are rejected", () => {
  const lab = new Lab(71);
  lab.run(160);
  assert.equal(lab.memory[states[0]].length, 60);
  assert.equal(lab.memory[states[1]].length, 60);
  assert.throws(() => new Lab(-1));
  assert.throws(() => new Lab(1.1));
  assert.throws(() => lab.run(161));
  assert.throws(() => lab.imagine("invalid", actions[0]));
  assert.throws(() => lab.test("no-such-hypothesis"));
  assert.equal(lab.document().events.length, 320);
});
