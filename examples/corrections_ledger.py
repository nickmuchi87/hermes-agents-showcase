"""A standing-corrections ledger the model never writes to.

Sanitized, runnable sketch of the fleet's corrections loop (chapter 25).
The real thing mirrors entries into a shared memory store and rebuilds a
ground-truth file the brief composer injects; this sketch keeps the part
that carries the design weight: a deterministic writer with dedup,
retraction, atomic writes, and system-clock dates. The LLM's only job is
to supply the fact text. Everything else is owned by this code, because
the one time the model held the pen it stamped an entry with a future
date it invented.

Run it (stdlib only, no keys, no network):

    python examples/corrections_ledger.py

It exercises the ledger in a temp directory and prints each step.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime


class Ledger:
    """items: the standing corrections. retracted: normalized text of removed
    ones, kept so a stale mirror of a retracted fact can be recognized and
    suppressed instead of drifting back in as a 'caution'."""

    def __init__(self, path: str):
        self.path = path

    # -- storage -----------------------------------------------------------
    def _load(self) -> dict:
        """Absent file: empty ledger. UNREADABLE file: raise, never return
        empty. Returning [] here would make the next save overwrite the whole
        ledger with a single entry. Corruption must be loud."""
        if not os.path.exists(self.path):
            return {"items": [], "retracted": []}
        with open(self.path) as fh:
            doc = json.load(fh)  # corrupt JSON raises, and that is the point
        if not isinstance(doc, dict) or not isinstance(doc.get("items"), list):
            raise SystemExit(f"{self.path}: unexpected shape, refusing to overwrite")
        doc.setdefault("retracted", [])
        return doc

    def _save(self, doc: dict) -> None:
        """Atomic write plus a dated backup. A truncated ledger silently loses
        ground truth; a single rolling backup means two removals in a row
        destroy the audit trail of the first."""
        d = os.path.dirname(self.path) or "."
        if os.path.exists(self.path):
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            with open(self.path) as src, open(f"{self.path}.bak-{stamp}", "w") as dst:
                dst.write(src.read())
        fd, tmp = tempfile.mkstemp(dir=d, prefix=".ledger-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w") as fh:
                json.dump(doc, fh, indent=1)
                fh.flush()
                os.fsync(fh.fileno())  # survive a hard reboot mid-write
            os.replace(tmp, self.path)
        except Exception:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    # -- the API the fleet actually uses -----------------------------------
    @staticmethod
    def _norm(text: str) -> str:
        return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", (text or "").lower())).strip()

    def add(self, fact: str) -> str:
        if len(fact.strip()) < 8:
            return "too short: give a full sentence"
        doc = self._load()
        today = datetime.now().strftime("%Y-%m-%d")  # system clock, never the model
        norm = self._norm(fact)
        # Re-adding something previously retracted un-retracts it.
        doc["retracted"] = [r for r in doc["retracted"] if r != norm]
        for item in doc["items"]:
            if self._norm(item["fact"]) == norm:
                item["noted_at"] = today  # refresh, never duplicate
                self._save(doc)
                return f"already recorded (refreshed {today})"
        doc["items"].append({"fact": fact.strip(), "noted_at": today})
        self._save(doc)
        return f"recorded ({today})"

    def remove(self, index: int) -> str:
        doc = self._load()
        if not 0 <= index < len(doc["items"]):
            return f"no entry {index}"
        gone = doc["items"].pop(index)
        norm = self._norm(gone["fact"])
        if norm not in doc["retracted"]:
            doc["retracted"].append(norm)  # keeps a stale mirror suppressible
        self._save(doc)
        return f"removed: {gone['fact'][:60]}"

    def ground_truth_block(self) -> str:
        """What the brief composer injects, LAST in its context. Empty ledger
        injects nothing at all: no 'no corrections on record' noise."""
        doc = self._load()
        if not doc["items"]:
            return ""
        lines = ["STANDING CORRECTIONS (authoritative, obey these):"]
        for item in doc["items"]:
            lines.append(f"- [{item['noted_at']}] {item['fact']}")
        return "\n".join(lines)


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        led = Ledger(os.path.join(d, "corrections.json"))

        print("1.", led.add("The insurance renewal is done. Do not raise it again."))
        print("2.", led.add("the insurance renewal is DONE!! do not raise it again"), "(dedup)")
        print("3.", led.add("The next rate decision is the 12th, not the 11th."))
        print()
        print(led.ground_truth_block())
        print()
        print("4.", led.remove(0))
        doc = led._load()
        print("5. retracted list now holds:", doc["retracted"][0][:40], "...")
        print("6. block after retraction:")
        print(led.ground_truth_block())
        assert "insurance" not in led.ground_truth_block()
        assert "rate decision" in led.ground_truth_block()
        print()
        print("ok: retraction removed the fact everywhere the composer looks")


if __name__ == "__main__":
    main()
