"""Render the actual recorded benchmark, with no synthetic fallback."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2] / "evidence/benchmarks"
records = json.loads((ROOT / "results.json").read_text())
details = json.loads((ROOT / "trial-details.json").read_text())
primary = [row for row in records if row["test_id"] == "FT-01"]
baseline = {row["trial"]: row["baseline_packet_loss_pct"] for row in details if row["test_id"] == "FT-01"}
if not primary:
    raise SystemExit("Run the FT-01 benchmark before generating the chart.")

plt.rcParams.update({
    "figure.facecolor": "#0d1728", "axes.facecolor": "#111f34", "axes.edgecolor": "#879bb5",
    "axes.labelcolor": "#e9f2ff", "xtick.color": "#d6e4f6", "ytick.color": "#d6e4f6",
    "text.color": "#e9f2ff", "grid.color": "#34465e", "font.size": 10,
})
fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
trials = [row["trial"] for row in primary]
width = 0.25
for offset, key, label, color in (
    (-width, "detection_s", "Detected", "#7bc9ff"),
    (0, "convergence_s", "Route stable", "#13d6ba"),
    (width, "recovery_s", "HTTP stable", "#738cf5"),
):
    data = [(row["trial"] + offset, row[key]) for row in primary if row[key] is not None]
    if data:
        left.bar(*zip(*data), width=width, label=label, color=color)
max_timing = max((row[key] for row in primary for key in
                  ("detection_s", "convergence_s", "recovery_s") if row[key] is not None), default=1)
left.set(title="Time from primary VPN fault", ylabel="Seconds", xlabel="Trial",
         xticks=trials, ylim=(0, max_timing * 1.32))
for offset, values, label, color in (
    (-0.16, [baseline.get(row["trial"]) for row in primary], "Pre-fault baseline", "#7bc9ff"),
    (0.16, [row["packet_loss_pct"] for row in primary], "Fault and recovery window", "#f4a96b"),
):
    data = [(t + offset, v) for t, v in zip(trials, values) if v is not None]
    if data:
        right.bar(*zip(*data), width=0.32, label=label, color=color)
right.set(title="ICMP packet loss", ylabel="Packet loss (%)", xlabel="Trial", xticks=trials, ylim=(0, 100))
for ax in (left, right):
    ax.grid(axis="y", alpha=0.55)
    ax.set_axisbelow(True)
    ax.legend(facecolor="#111f34", edgecolor="#879bb5")
fig.suptitle("Project Phoenix | FT-01 primary VPN failover\nRecorded in Docker on an x86-64 Linux VM — not Azure or macOS")
fig.savefig(ROOT / "primary-failover.png", dpi=145)
