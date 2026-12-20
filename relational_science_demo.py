"""Two valid histories can share a final state: replay and an external anchor."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from iel1_core import Transition, canonical_json
from iel1_storage_v2 import LEDGER_FILE, append_transition, init_ledger, verify_ledger


def require(condition: bool, description: str) -> None:
    if not condition:
        raise RuntimeError(description)


def run() -> dict:
    with TemporaryDirectory(prefix="iel-recognition-demo-") as tmp:
        a, b = Path(tmp) / "history-a", Path(tmp) / "history-b"
        for folder in (a, b):
            init_ledger(str(folder), information_scalar=42, entropy0=0)
        entry_a = append_transition(str(a), Transition({"type": "effect"}, 123))
        entry_b = append_transition(str(b), Transition({"type": "effect"}, 124))
        report_a, report_b = verify_ledger(str(a)), verify_ledger(str(b))
        require(report_a["ok"] and report_b["ok"], "both genuine histories must replay")
        final = {"I": 42, "E": 12, "theta": 1}
        require(report_a["final_state"] == report_b["final_state"] == final,
                "both histories must have the same declared final state")
        require(entry_a.state_hash == entry_b.state_hash, "same state commitment expected")
        require(entry_a.tau_hash != entry_b.tau_hash, "distinct transition commitments expected")
        require(entry_a.commit_hash != entry_b.commit_hash, "distinct entry commitments expected")

        # Model an observer retaining a trusted earlier head independently.
        # The demo does not provide external timestamping or authenticate that head.
        retained_head = entry_a.commit_hash
        require(report_a["last_commit_hash"] == retained_head, "original head mismatch")
        require(report_b["last_commit_hash"] != retained_head, "alternate history must differ")

        # Change the effect while leaving its original stored commitment intact.
        ledger = a / LEDGER_FILE
        rec = json.loads(ledger.read_text(encoding="utf-8"))
        rec["tau"]["effect_units"] = 124
        ledger.write_text(canonical_json(rec) + "\n", encoding="utf-8")
        modified = verify_ledger(str(a))
        require(not modified["ok"], "an unrehashed edit must fail replay")

        return {
            "evidence_class": "SYNTHETIC_EXACT_LOCAL_REPLAY",
            "start_state": {"I": 42, "E": 0, "theta": 0},
            "shared_final_state": final,
            "history_a": {"effect": 123, "valid_replay": report_a["ok"],
                          "commit_hash": entry_a.commit_hash},
            "history_b": {"effect": 124, "valid_replay": report_b["ok"],
                          "commit_hash": entry_b.commit_hash},
            "same_state_hash": entry_a.state_hash == entry_b.state_hash,
            "distinct_transition_hash": entry_a.tau_hash != entry_b.tau_hash,
            "unrehashed_edit_rejected": not modified["ok"],
            "alternate_valid_history_differs_from_retained_head": (
                report_b["last_commit_hash"] != retained_head),
            "scope": "Declared synthetic effects and internal ledger consistency only; external head authenticity and input truth are not established."
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, help="Compare against a committed JSON result")
    args = parser.parse_args()
    result = run()
    if args.verify:
        expected = json.loads(args.verify.read_text(encoding="utf-8"))
        require(result == expected, "replay does not match committed result")
        print("PASS: relational science demonstration")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
