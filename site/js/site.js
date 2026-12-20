"use strict";

const byId = id => document.getElementById(id);
const network = document.querySelector(".network");
const devices = {
  hq: ["Budapest HQ", "10.10.0.0/16 · AS65010 · VLANs 10, 20, 30, 40 and management 80 · VRRP gateways."],
  primary: ["hq1 · Edge A", "phoenix-hq1-1 · AS65010 · preferred BGP session over local IPsec 10.250.0.0/30."],
  backup: ["hq2 · Edge B", "phoenix-hq2-1 · AS65010 · alternate BGP session over local IPsec 10.250.0.4/30."],
  hub: ["azhub · Azure hub emulator", "phoenix-azhub-1 · 10.20.0.0/16 · AS65515 · DNS 10.20.3.4 (azdns locally); Azure-managed behavior is unverified."],
  prod: ["Production spoke", "10.30.10.0/24 · prod 10.30.10.10 and database 10.30.10.11."],
  shared: ["Development and shared services", "10.40.0.0/16 and 10.50.0.0/16 · separately segmented dev and monitoring services."],
  branch: ["fra · Frankfurt branch", "phoenix-fra-1 · AS65060 · peers with hq1/hq2 over 10.250.1.4/30 and 10.250.1.8/30. London (AS65070) is reserved."]
};
const replay = [
  ["primary", "Healthy baseline: preferred path selected."],
  ["backup", "Primary fault: routing selects the alternate path in this design."],
  ["backup", "Verification: check application probes and the return route."],
  ["primary", "Primary restored: verify stable convergence and document the trial."]
];
const signals = {
  routing: "Compare tunnel availability, BGP state, latency, packet loss and throughput. Look for an alternate next hop after a fault.",
  dns: "Compare a normal client query and a direct authority query. Distinguish a timeout from a negative answer.",
  app: "Compare service probes before the fault, during route changes and after sustained restoration.",
  hosts: "Check CPU, memory, interface utilisation and scrape status to separate service problems from host pressure."
};
const costs = {
  local: "Local lab: €0 recurring cloud spend target; existing hardware, power and optional disk costs are separate.",
  azure: "Temporary Azure: estimate current SKU-hours plus transfers, endpoints, IPs and logs. Deploy only after explicit approval and confirmed coverage; then delete and recheck.",
  pages: "GitHub Pages: no dedicated backend or Azure spend; confirm current free-hosting and repository eligibility."
};

function setPath(path) {
  network.dataset.path = path;
  byId("primary").setAttribute("aria-pressed", String(path === "primary"));
  byId("backup").setAttribute("aria-pressed", String(path === "backup"));
  byId("path-status").textContent = path === "primary"
    ? "Preferred: HQ → hq1 → azhub → production."
    : "Alternate: HQ → hq2 → azhub → production; hq1 can remain the first-hop gateway.";
}

for (const button of network.querySelectorAll("[data-device]")) {
  button.addEventListener("click", () => {
    network.querySelector("[aria-pressed=true]").setAttribute("aria-pressed", "false");
    button.setAttribute("aria-pressed", "true");
    const [title, detail] = devices[button.dataset.device];
    byId("device-title").textContent = title;
    byId("device-detail").textContent = detail;
  });
}
for (const path of ["primary", "backup"]) byId(path).addEventListener("click", () => setPath(path));

let replayIndex = 0;
function setReplay(index) {
  replayIndex = index;
  setPath(replay[index][0]);
  byId("replay").textContent = (index + 1) + " / " + replay.length + " — " + replay[index][1];
}
byId("step").addEventListener("click", () => setReplay((replayIndex + 1) % replay.length));
byId("reset").addEventListener("click", () => setReplay(0));
byId("signal").addEventListener("change", event => {
  byId("signal-detail").textContent = signals[event.target.value];
});
byId("cost-mode").addEventListener("change", event => {
  byId("cost-detail").textContent = costs[event.target.value];
});

function element(tag, value) {
  const item = document.createElement(tag);
  if (value !== undefined) item.textContent = value;
  return item;
}
const config = window.phoenixConfig;
if (config.repository) {
  byId("repository").href = config.repository;
  byId("repository").hidden = false;
  byId("source-pending").hidden = true;
}
for (const entry of config.videos) {
  const player = element("video");
  player.controls = true;
  player.preload = "none";
  player.src = entry.src;
  const track = element("track");
  track.kind = "captions";
  track.label = "English";
  track.srclang = "en";
  track.src = entry.captions;
  player.append(track);
  byId("videos").append(element("h3", entry.title), element("p", entry.label), player);
  byId("video-pending").hidden = true;
}

const display = value => new Intl.NumberFormat("en", { maximumFractionDigits: 2 }).format(value);
function renderEvidence(rows) {
  const environment = byId("environment").value;
  const metric = byId("metric").value;
  const unit = metric === "packet_loss_pct" ? "%" : "s";
  const filtered = rows.filter(row => environment === "all" || environmentKey(row.environment) === environment);
  const measured = filtered.filter(row => row[metric] !== null);
  const max = measured.reduce((high, row) => Math.max(high, row[metric]), 0);
  const successes = filtered.filter(row => row.success).length;
  const average = measured.reduce((total, row) => total + row[metric] / measured.length, 0);
  const status = filtered.length
    ? successes + "/" + filtered.length + " successful trials. " +
      (measured.length ? "Mean: " + display(average) + " " + unit + " (" + measured.length + " observations)." : "No observations for this metric.")
    : "No measured trials for this environment.";
  byId("summary").textContent = status;
  const bars = document.createDocumentFragment();
  const table = document.createDocumentFragment();
  for (const row of filtered) {
    const key = row.test_id + " / " + row.trial;
    const value = row[metric] === null ? "Not recorded" : display(row[metric]) + " " + unit;
    const tr = element("tr");
    const scope = row.environment === "azure" ? "Azure" :
      row.environment === "local" ? "Local" : localEvidenceLabel;
    for (const cell of [key, row.scenario, scope, value, row.success ? "Success" : "Unsuccessful", row.timestamp]) {
      tr.append(element("td", cell));
    }
    table.append(tr);
    if (row[metric] === null) continue;
    const li = element("li");
    const track = element("div");
    const fill = element("div");
    track.className = "track";
    track.setAttribute("aria-hidden", "true");
    fill.className = "fill";
    fill.style.width = (max === 0 ? 0 : row[metric] / max * 100) + "%";
    track.append(fill);
    li.append(element("span", key + " · " + environmentKey(row.environment)), track, element("span", value));
    bars.append(li);
  }
  byId("chart").replaceChildren(bars);
  byId("trial-rows").replaceChildren(table);
}

loadEvidence().then(({ rows, format, issues }) => {
  const warning = issues ? " Some benchmark data could not be read or did not match the schema." : "";
  byId("metric-status").textContent = rows.length
    ? rows.length + " reported trials · " + format.toUpperCase() + " export. Not live telemetry." + warning
    : "No measured results yet." + warning;
  if (!rows.length) return;
  byId("results").hidden = false;
  renderEvidence(rows);
  for (const id of ["environment", "metric"]) byId(id).addEventListener("change", () => renderEvidence(rows));
});
