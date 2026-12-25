(function () {
  "use strict";
  const {experiment, policies, scenarios} = window.Beyond71Studio;
  const $ = id => document.getElementById(id);
  const notes = {
    stationary: "Rewards are stable. Public cues approximately match the underlying expected utility.",
    drift: "At the midpoint, reward rankings change without announcement. Initial cues remain unchanged.",
    noisy: "Public cues are independent of true rewards; trusting them may hurt.",
    misleading: "Public cues reverse the true reward ranking, with noise."
  };
  let last = null;
  function element(tag, text, cls) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  const fmt = x => x.toFixed(4);
  const delta = x => (x > 0 ? "+" : "") + fmt(x);
  const selected = () => Array.from(document.querySelectorAll('input[name="policy"]:checked'), x => x.value);
  function updateBaseline() {
    const options = selected(), old = $("baseline").value;
    $("baseline").replaceChildren(...options.map(p => {
      const option = element("option", policies[p]); option.value = p; return option;
    }));
    if (options.includes(old)) $("baseline").value = old;
  }
  function configure() {
    return {scenario: $("scenario").value, seed: Number($("seed").value), trials: Number($("trials").value),
      steps: Number($("steps").value), selected: selected(), baseline: $("baseline").value};
  }
  function table(headers, rows) {
    const wrapper = element("div", undefined, "table-scroll");
    const t = element("table"), head = element("thead"), heading = element("tr"), body = element("tbody");
    for (const text of headers) { const th = element("th", text); th.scope = "col"; heading.append(th); }
    head.append(heading); t.append(head);
    for (const row of rows) {
      const tr = element("tr");
      row.forEach((value, i) => {const cell = element(i ? "td" : "th", value); if (!i) cell.scope = "row"; tr.append(cell);});
      body.append(tr);
    }
    t.append(body); wrapper.append(t); return wrapper;
  }
  function render(result) {
    const config = result.configuration, summary = result.summary;
    const best = [...config.selected].sort((a,b)=>summary[b].mean_utility-summary[a].mean_utility)[0];
    const panel = element("div", undefined, "summary-card");
    panel.append(element("small", "Highest average utility in this run"),
      element("strong", policies[best] + " · " + fmt(summary[best].mean_utility)),
      element("small", "Δ " + delta(summary[best].delta_vs_baseline) + " vs " + policies[config.baseline] + " · not a universal finding"));
    const chart = element("div", undefined, "chart");
    for (const p of config.selected) {
      const row = element("div", undefined, "chart-row" + (p === config.baseline ? " baseline" : ""));
      const track = element("div", undefined, "track"), bar = element("span", undefined, "bar");
      bar.style.width = (summary[p].mean_utility * 100) + "%";
      track.setAttribute("aria-hidden", "true"); track.append(bar);
      row.append(element("span", policies[p] + (p === config.baseline ? " (base)" : ""), "chart-label"),
        track, element("strong", fmt(summary[p].mean_utility))); chart.append(row);
    }
    const detail = element("details", undefined, "details");
    detail.append(element("summary", "Inspect first-trial simulated evidence"));
    for (const p of config.selected) {
      detail.append(element("h3", policies[p]),
        table(["Step","Context","Action","Predicted","Observed","Prior weight"],result.trials[0].outcomes[p].trace.map(r=>[
          r.step+1,r.context === 0 ? "Needed":"Sufficient",r.action,fmt(r.prediction),fmt(r.observed),fmt(r.prior_weight)
        ])));
    }
    $("result-body").replaceChildren(panel, element("h3","Mean utility · 0–1"), chart,
      element("h3","Paired comparison"),
      table(["Policy","Δ utility","Wins / ties / losses","First half","Second half","Prediction MSE"],
        config.selected.map(p=>[policies[p],delta(summary[p].delta_vs_baseline),
          [summary[p].wins,summary[p].ties,summary[p].losses].join(" / "),
          fmt(summary[p].first_half),fmt(summary[p].second_half),fmt(summary[p].mean_squared_prediction_error)])),
      element("p","Each trial is paired by seed. A negative delta means the policy lost on average against the selected baseline. Prediction error is descriptive of the chosen actions.","subtle"),
      detail);
    $("status").textContent = scenarios[config.scenario] + " · " + config.trials + " trials · " + config.steps + " decisions each · seed " + config.seed + " · evidence recorded.";
    $("download").disabled = false;
  }
  $("config").addEventListener("submit", event => {
    event.preventDefault();
    try { last = experiment(configure()); render(last); }
    catch(error) { $("status").textContent = error.message; }
  });
  $("scenario").addEventListener("change", () => { $("scenario-note").textContent = notes[$("scenario").value]; });
  document.querySelectorAll('input[name="policy"]').forEach(input => input.addEventListener("change", updateBaseline));
  $("download").addEventListener("click", () => {
    if (!last) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(last,null,2)+"\n"],{type:"application/json"}));
    const link = element("a");link.href=url;link.download="beyond71-studio-"+last.configuration.scenario+"-"+last.configuration.seed+".json";
    document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  $("config").addEventListener("change", () => {
    if (last) $("status").textContent = "Settings changed. The displayed results and download still belong to the previous run (" +
      scenarios[last.configuration.scenario] + ", seed " + last.configuration.seed + "). Run again to update.";
  });
  $("scenario-note").textContent = notes[$("scenario").value];
  updateBaseline();
})();
