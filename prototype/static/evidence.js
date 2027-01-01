// Aggregate output of experiments/transfer.py. Individual rows stay offline.
export async function benchmark({ el, note }) {
  const box = document.getElementById("benchmark");
  const picker = document.getElementById("cohort");
  const response = await fetch("/transfer.csv");
  if (!response.ok) throw Error("Benchmark unavailable");
  const [header, ...lines] = (await response.text()).trim().split(/\r?\n/);
  const names = header.split(",");
  const rows = lines.map((line) =>
    Object.fromEntries(line.split(",").map((v, i) => [names[i], v])),
  );
  function show() {
    const results = rows.filter((r) => r.test === picker.value);
    const ref = results[0];
    box.replaceChildren();
    const scores = [
      ["Personalised regression", ref.mae],
      ["Frozen study mean", ref.base_mae],
      ["Last measurement", results[1].base_mae],
      ["Last + study change", results[2].base_mae],
    ];
    el(box, "h3", "Mean absolute error · " + ref.n + " people");
    note(
      box,
      "Percentage points of change from baseline. Shorter bars indicate smaller errors.",
    );
    const max = Math.max(...scores.map((s) => +s[1]));
    for (const [label, value] of scores) {
      const line = el(box, "div", null, "benchmarkLine");
      el(line, "span", label);
      const bar = el(line, "span", null, "meter");
      bar.setAttribute("role", "meter");
      bar.setAttribute("aria-valuemin", 0);
      bar.setAttribute("aria-valuemax", max);
      bar.setAttribute("aria-valuenow", value);
      el(bar, "i").style.width = `${(value / max) * 100}%`;
      bar.setAttribute("aria-label", label);
      el(line, "b", Number(value).toFixed(2));
    }
    const delta = results[2];
    note(
      box,
      "The regression missed by " +
        Number(delta.delta).toFixed(2) +
        " points more on average than adding the training study’s average change to each person’s last measurement. The 95% paired bootstrap interval for that difference was " +
        Number(delta.low).toFixed(2) +
        " to " +
        Number(delta.high).toFixed(2) +
        " points.",
    );
    note(
      box,
      "The nominal 80% range included " +
        Math.round(ref.coverage * ref.n) +
        " of " +
        ref.n +
        " results and spanned " +
        Number(ref.width).toFixed(1) +
        " points. These data cannot establish coverage for gym forecasts.",
    );
  }
  picker.onchange = show;
  show();
}
