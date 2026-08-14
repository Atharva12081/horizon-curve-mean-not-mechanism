"""Shared data loading + cell construction for the frailty/identification analyses.

Design decisions encoded here:
  * unit of analysis = (model, task_id) cell; runs within a cell are the repeats
  * clustering unit for ALL uncertainty = task_family (tasks within a family are
    near-duplicates; treating tasks as independent overstates precision)
  * we keep every run, including fatal_error runs, in the main spec, and test
    dropping them as a robustness check
"""
import json, collections, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "runs_1_1.jsonl")

ORDER = ["gpt_4_1106_inspect", "gpt_4_turbo_inspect", "claude_3_opus_inspect",
         "claude_3_5_sonnet_20240620_inspect", "claude_3_5_sonnet_20241022_inspect",
         "o1_inspect", "claude_3_7_sonnet_inspect", "o3_inspect",
         "gpt_5_2025_08_07_inspect", "claude_4_opus_inspect",
         "claude_4_1_opus_inspect", "claude_opus_4_5_inspect",
         "gemini_3_pro", "claude_opus_4_6_inspect", "gpt_5_1_codex_max_inspect"]

SHORT = {
    "gpt_4_1106_inspect": "GPT-4 (1106)",
    "gpt_4_turbo_inspect": "GPT-4 Turbo",
    "claude_3_opus_inspect": "Claude 3 Opus",
    "claude_3_5_sonnet_20240620_inspect": "Claude 3.5 (Jun.)",
    "claude_3_5_sonnet_20241022_inspect": "Claude 3.5 (Oct.)",
    "o1_inspect": "o1",
    "claude_3_7_sonnet_inspect": "Claude 3.7 Sonnet",
    "o3_inspect": "o3",
    "gpt_5_2025_08_07_inspect": "GPT-5",
    "claude_4_opus_inspect": "Claude 4 Opus",
    "claude_4_1_opus_inspect": "Claude 4.1 Opus",
    "claude_opus_4_5_inspect": "Claude Opus 4.5",
    "gemini_3_pro": "Gemini 3 Pro",
    "claude_opus_4_6_inspect": "Claude Opus 4.6",
    "gpt_5_1_codex_max_inspect": "GPT-5.1 Codex Max",
}


def load(path=DATA):
    with open(path, encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    return [r for r in rows if r["model"] != "human"]


class Cells:
    """(model, task) cells with >= min_runs repeats."""

    def __init__(self, rows, model, source="HCAST", min_runs=4, run_filter=None,
                 task_filter=None):
        d = collections.defaultdict(list)
        for r in rows:
            if r["model"] != model:
                continue
            if source is not None and r["task_source"] != source:
                continue
            if run_filter is not None and not run_filter(r):
                continue
            d[r["task_id"]].append(r)
        self.tid, self.T, self.n, self.k, self.fam = [], [], [], [], []
        self.runs = []
        for tid, rs in sorted(d.items()):
            if len(rs) < min_runs:
                continue
            if task_filter is not None and not task_filter(tid, rs):
                continue
            rs = sorted(rs, key=lambda r: r["started_at"] or 0)
            self.tid.append(tid)
            self.T.append(rs[0]["human_minutes"])
            self.n.append(len(rs))
            self.k.append(int(sum(r["score_binarized"] for r in rs)))
            self.fam.append(rs[0]["task_family"])
            self.runs.append(rs)
        self.T = np.array(self.T, float)
        self.n = np.array(self.n, int)
        self.k = np.array(self.k, int)
        self.fam = np.array(self.fam, dtype=object)
        self.tid = np.array(self.tid, dtype=object)

    def __len__(self):
        return len(self.T)

    @property
    def x(self):
        return np.log2(self.T)


def cluster_boot_idx(fam, rng):
    """Resample whole task_families with replacement -> row index array."""
    fams = np.unique(fam)
    pick = rng.choice(len(fams), len(fams), replace=True)
    idx = []
    lookup = {f: np.flatnonzero(fam == f) for f in fams}
    for j in pick:
        idx.append(lookup[fams[j]])
    return np.concatenate(idx)
