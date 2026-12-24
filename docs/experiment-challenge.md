# Guided experiment challenge: when should a policy stop exploring?

This challenge takes roughly one short local session. It needs only Python and the repository source.

## Question

If the adaptive policy forgets older feedback faster, does it recover more quickly after a hidden change? What does that cost in the stationary control?

## Step 1 — development set

Run all three scenarios with two experience windows, keeping trials and seeds matched:

```bash
python3 -m project71.report --seed 1000 --trials 30 --window 12 --output reports/dev-window12.html
python3 -m project71.report --seed 1000 --trials 30 --window 36 --output reports/dev-window36.html
```

Inspect the paired utility differences, first- and second-half utility, regret, and win/loss counts. Record what happened in each scenario, including stationary. Form a testable prediction before moving on.

## Step 2 — held-out check

Choose your preferred window only from the development results. Compare it against the default window using a disjoint seed range:

```bash
python3 -m project71.report --seed 2000 --trials 100 --window 24 --output reports/test-default.html
# Replace 12 below with the window selected in Step 1.
python3 -m project71.report --seed 2000 --trials 100 --window 12 --output reports/test-candidate.html
```

Observe the default result as the baseline, state your predicted change, and measure against matched constraints and seeds. Do not use the held-out set to choose new parameters and then describe it as an independent check. A negative result is a valid outcome.

## Step 3 — explain your findings

A useful contribution contains:
- Prediction written before held-out testing.
- Exact commands, code revision, parameters, and seed ranges.
- Paired results and the stationary control, including cases where fixed wins.
- A short limitation: these results came from one synthetic scenario family.
- The next test you would run.

## Optional — inspect the experience JSON

```bash
python3 -m project71.intuition --steps 12 --experience-log reports/challenge-experience.json
python3 -m project71.experience reports/challenge-experience.json
```

Confirm that the replay excludes 12 hypotheses and counts exactly 12 executed synthetic observations across the available context/action pairs. An untested hypothetical prediction is not a fact.

Share results through the repository's ordinary issue or pull-request workflow if you have appropriate access. Do not upload any private or sensitive data.
