"use strict";

const columns = [
  "test_id", "scenario", "trial", "detection_s", "recovery_s", "convergence_s",
  "packet_loss_pct", "interruption_s", "success", "environment", "timestamp"
];
const metrics = columns.slice(3, 8);
const localEvidence = "Linux x86_64, Docker Compose local emulation; not Azure or macOS";
const localEvidenceLabel = "Measured in Docker on a Linux x86-64 VM (not MacBook, not Azure)";

function environmentKey(value) {
  return value === localEvidence ? "local" : value;
}

function readCsv(input) {
  const parsed = [];
  let row = [], field = "", quoted = false, closed = false;
  const push = () => {
    row.push(field);
    field = "";
    closed = false;
  };
  const finish = () => {
    push();
    if (row.some(Boolean)) parsed.push(row);
    row = [];
  };
  const source = input.replace(/^\uFEFF/, "");
  for (let i = 0; i < source.length; i++) {
    const char = source[i];
    if (quoted) {
      if (char !== '"') field += char;
      else if (source[i + 1] === '"') {
        field += char;
        i++;
      } else {
        quoted = false;
        closed = true;
      }
    } else if (char === ",") {
      push();
    } else if (char === "\n" || char === "\r") {
      finish();
      if (char === "\r" && source[i + 1] === "\n") i++;
    } else if (char === '"' && !field && !closed) {
      quoted = true;
    } else {
      if (char === '"' || closed) throw new Error("Invalid CSV quoting");
      field += char;
    }
  }
  if (quoted) throw new Error("Unterminated CSV field");
  finish();
  const header = parsed.shift();
  if (!header || header.length !== columns.length || new Set(header).size !== columns.length ||
      !columns.every(key => header.includes(key))) throw new Error("Unexpected CSV header");
  return parsed.map(values => {
    if (values.length !== header.length) return null;
    const item = Object.fromEntries(header.map((key, i) => [key, values[i]]));
    item.trial = Number(item.trial);
    for (const key of metrics) item[key] = item[key].trim() === "" ? null : Number(item[key]);
    if (/^(true|false)$/i.test(item.success)) item.success = item.success.toLowerCase() === "true";
    return item;
  });
}

function validRow(row) {
  return row && typeof row.test_id === "string" && /^FT-(0[1-9]|10)$/.test(row.test_id) &&
    typeof row.scenario === "string" && row.scenario.trim() &&
    Number.isInteger(row.trial) && row.trial > 0 && typeof row.success === "boolean" &&
    ["local", "azure"].includes(environmentKey(row.environment)) && typeof row.timestamp === "string" &&
    /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$/.test(row.timestamp) &&
    Number.isFinite(Date.parse(row.timestamp)) &&
    metrics.every(key => row[key] === null ||
      (Number.isFinite(row[key]) && row[key] >= 0 &&
       (key !== "packet_loss_pct" || row[key] <= 100)));
}

async function loadEvidence(fetcher = fetch) {
  let issues = false;
  for (const format of ["json", "csv"]) {
    try {
      const response = await fetcher("data/results." + format);
      if (response.status === 404) continue;
      if (!response.ok) throw new Error("Unavailable evidence");
      const raw = format === "json" ? await response.json() : readCsv(await response.text());
      if (!Array.isArray(raw)) throw new Error("Expected benchmark array");
      const rows = raw.filter(validRow);
      issues ||= raw.length !== rows.length;
      if (rows.length) return { rows, format, issues };
    } catch {
      issues = true;
    }
  }
  return { rows: [], issues };
}

if (typeof module !== "undefined") module.exports = { readCsv, validRow, loadEvidence };
