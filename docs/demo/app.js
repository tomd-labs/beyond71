(function () {
  "use strict";
  const {Lab} = window.Beyond71;
  const $ = id => document.getElementById(id);
  const contextNames = {resource_needed: "Resource needed", resource_sufficient: "Resource sufficient"};
  const actionNames = {high_exposure: "High exposure", moderate_exposure: "Moderate exposure", no_exposure: "No exposure"};
  let lab = new Lab(71), context = "resource_needed", action = "high_exposure", pending = null;
  const fmt = value => value === null ? "Unknown" : value.toFixed(3);

  function announce(message) { $("announce").textContent = message; }
  function text(tag, content, className) {
    const el = document.createElement(tag);
    el.textContent = content;
    if (className) el.className = className;
    return el;
  }
  function feedback(title, description, values) {
    const box = $("feedback");
    box.replaceChildren(text("strong", title), text("p", description));
    if (values) {
      const row = text("div", "", "feedback-values");
      for (const [label, value] of Object.entries(values)) {
        const item = text("span", label);
        item.append(text("b", fmt(value)));
        row.append(item);
      }
      box.append(row);
    }
  }

  function renderActions(focusAction = false) {
    const destination = $("actions");
    destination.replaceChildren();
    const recommended = lab.recommendation(context);
    for (const option of lab.alternatives(context)) {
      const card = document.createElement("label");
      card.className = "action-card";
      const left = document.createElement("div");
      const title = text("span", "", "action-title");
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "action";
      radio.value = option.action;
      radio.checked = action === option.action;
      radio.setAttribute("aria-label", actionNames[option.action]);
      radio.addEventListener("change", () => {
        action = option.action;
        abandonPending();
        // Native focus and keyboard radio navigation stay intact when the
        // selection changes. Re-render only when evidence/context changes.
        updateControls();
        announce("Selected " + actionNames[action] + ".");
      });
      title.append(radio, text("span", actionNames[option.action]));
      left.append(title);
      const meta = text("div", "", "action-meta");
      meta.append(text("span", option.observations + " observations"));
      if (option.action === recommended) meta.append(text("span", "Policy pick", "recommended"));
      left.append(meta);
      const right = document.createElement("div");
      const metrics = text("div", "", "metrics");
      for (const [label, value] of Object.entries({Benefit: option.expected_outcome.benefit,
            Hazard: option.expected_outcome.hazard, Utility: option.expected_outcome.utility})) {
        const item = document.createElement("div");
        item.append(text("small", label), text("strong", fmt(value), value === null ? "unknown" : ""));
        metrics.append(item);
      }
      right.append(metrics, text("div", "Uncertainty bonus input: " + fmt(option.uncertainty), "uncertainty"));
      card.append(left, right);
      destination.append(card);
      if (focusAction && radio.checked) radio.focus();
    }
  }

  function renderMemory() {
    const counts = lab.counts();
    $("recorded").textContent = counts.recorded;
    $("imagined").textContent = counts.imagined;
    $("untested").textContent = counts.untested;
    const retained = $("context-memory");
    retained.replaceChildren();
    for (const state of Object.keys(contextNames)) {
      const line = document.createElement("div");
      line.append(text("span", contextNames[state]), text("strong", lab.memory[state].length + " retained"));
      retained.append(line);
    }
    const log = $("log");
    log.replaceChildren();
    const latest = lab.events.slice(-8).reverse();
    if (!latest.length) log.append(text("li", "Nothing recorded yet.", "empty"));
    for (const event of latest) {
      const li = document.createElement("li");
      li.append(text("span", event.kind === "imagined" ? "IDEA" : "TEST",
        "log-tag" + (event.kind === "simulated" ? " recorded" : "")));
      const detail = document.createElement("div");
      detail.append(text("strong", actionNames[event.action]), text("small", contextNames[event.situation.context] +
        (event.observed_feedback ? " · Utility " + fmt(event.observed_feedback.utility) : " · Unconfirmed hypothesis")));
      li.append(detail);
      log.append(li);
    }
    $("export").disabled = lab.events.length === 0;
  }

  function abandonPending() {
    if (!pending) return;
    pending = null;
    feedback("Previous hypothesis kept as untested.", "Changing the situation or proposed action does not record evidence. Imagine the new choice, then test it.");
  }
  function updateControls() {
    $("test").disabled = !pending;
    $("imagine").disabled = !!pending;
  }
  function render() {
    renderActions();
    renderMemory();
    updateControls();
  }

  $("seed-form").addEventListener("submit", event => {
    event.preventDefault();
    const value = Number($("seed").value);
    try {
      lab = new Lab(value);
      pending = null;
      action = lab.recommendation(context);
      feedback("Fresh memory.", "Seed " + value + " is ready. Repeat the same sequence to reproduce the same observations.");
      render();
      announce("Lab reset. No evidence retained. Seed " + value + ".");
    } catch (error) { announce(error.message); }
  });
  document.querySelectorAll('input[name="context"]').forEach(radio => {
    radio.addEventListener("change", () => {
      context = radio.value;
      abandonPending();
      action = lab.recommendation(context);
      render();
      announce("Context changed to " + contextNames[context] + ". Separate evidence loaded.");
    });
  });
  $("recommend").addEventListener("click", () => {
    const next = lab.recommendation(context);
    if (next !== action) abandonPending();
    action = next;
    renderActions(true);
    updateControls();
    announce("Policy recommendation selected: " + actionNames[action] + ".");
  });
  $("imagine").addEventListener("click", () => {
    pending = lab.imagine(context, action);
    feedback("Imagined — not observed.", "This records the current prediction for " + actionNames[action].toLowerCase() +
      ". No observed feedback or memory update exists yet.");
    renderMemory();
    updateControls();
    announce("Hypothesis saved. Recorded evidence unchanged. Test hypothesis is available.");
    $("test").focus();
  });
  $("test").addEventListener("click", () => {
    if (!pending) return;
    const recorded = lab.test(pending.event_id);
    pending = null;
    feedback("Executed — synthetic outcome recorded.", contextNames[recorded.situation.context] + " · " +
      actionNames[recorded.action] + ". The selected action’s observed feedback is now part of context memory.",
      {Benefit: recorded.observed_feedback.benefit, Hazard: recorded.observed_feedback.hazard, Utility: recorded.observed_feedback.utility});
    render();
    announce("One synthetic observation recorded. Total recorded: " + lab.recorded + ".");
    // Restore a usable focus target because Test is now disabled.
    $("imagine").focus();
  });
  $("train").addEventListener("click", () => {
    abandonPending();
    const outcome = lab.run(12);
    action = lab.recommendation(context);
    feedback("12 interactions executed.", "The policy alternated both contexts using only its learned estimates at each decision. Most recent selected outcome: " +
      contextNames[outcome.situation.context] + " · " + actionNames[outcome.action] + ".",
      {Benefit: outcome.observed_feedback.benefit, Hazard: outcome.observed_feedback.hazard, Utility: outcome.observed_feedback.utility});
    render();
    announce("12 synthetic outcomes added. Total recorded: " + lab.recorded + ". Try switching contexts.");
  });
  $("export").addEventListener("click", () => {
    const payload = JSON.stringify(lab.document(), null, 2) + "\n";
    const url = URL.createObjectURL(new Blob([payload], {type: "application/json"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = "beyond71-experience-seed-" + lab.seed + ".json";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    announce("Synthetic experience JSON downloaded.");
  });
  action = lab.recommendation(context);
  render();
})();
