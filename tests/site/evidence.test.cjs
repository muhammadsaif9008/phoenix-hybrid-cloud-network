const test = require("node:test");
const assert = require("node:assert/strict");
const { readCsv, validRow, loadEvidence } = require("../../site/js/evidence.js");

const header = "test_id,scenario,trial,detection_s,recovery_s,convergence_s,packet_loss_pct,interruption_s,success,environment,timestamp\n";
const fixture = 'FT-01,"Parser fixture, ""not measured""",1,0,,2,0,2,false,local,2026-01-01T00:00:00Z';
const response = (body, status = 200) => new Response(body, { status });

test("parses quoted CSV, zero, missing metrics and an unsuccessful trial", () => {
  const [row] = readCsv("\uFEFF" + header + fixture + "\r\n");
  assert.equal(row.scenario, 'Parser fixture, "not measured"');
  assert.equal(row.detection_s, 0);
  assert.equal(row.recovery_s, null);
  assert.equal(row.success, false);
  assert.equal(Boolean(validRow(row)), true);
  assert.equal(validRow({ ...row, packet_loss_pct: 101 }), false);
  assert.throws(() => readCsv(header + '"unclosed'));
});

test("returns an empty evidence state for shipped schemas", async () => {
  const result = await loadEvidence(async path => response(path.endsWith("json") ? "[]" : header));
  assert.deepEqual(result, { rows: [], issues: false });
});

test("prefers valid JSON; falls back to CSV when JSON is empty or invalid", async () => {
  const [row] = readCsv(header + fixture);
  const json = await loadEvidence(async path => {
    assert.equal(path, "data/results.json");
    return response(JSON.stringify([row]));
  });
  assert.deepEqual(json, { rows: [row], format: "json", issues: false });
  for (const body of ["[]", "[{}]"]) {
    const csv = await loadEvidence(async path => response(path.endsWith("json") ? body : header + fixture));
    assert.deepEqual(csv, { rows: [row], format: "csv", issues: body !== "[]" });
  }
});

test("accepts the 14 recorded trials from both canonical exports", async () => {
  const { readFileSync } = require("node:fs");
  const load = name => readFileSync(new URL("../../evidence/benchmarks/results." + name, "file://" + __filename), "utf8");
  const json = await loadEvidence(async () => response(load("json")));
  const csv = await loadEvidence(async path => response(path.endsWith("json") ? "[]" : load("csv")));
  assert.equal(json.rows.length, 14);
  assert.equal(json.issues, false);
  assert.equal(csv.issues, false);
  assert.deepEqual(csv.rows, json.rows);
});
