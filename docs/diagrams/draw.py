"""Architecture diagram definitions.

Writes docs/diagrams/sketch-*.svg. Edit the specs here, never the SVGs.
Output is deterministic (seeded jitter).
"""

from pathlib import Path

from sketch import write_all

OUT = Path(__file__).resolve().parent

DIAGRAMS = {
    "sketch-architecture": {
        "title": "One downtime workflow at SYN-PLANT-HARBOR",
        "subtitle": "A planner correlates history, telemetry, crib stock and a procedure. "
        "A supervisor approves. Then one work order is written.",
        "rows": [
            {
                "label": "Plant sources (fixtures)",
                "color": "gray",
                "boxes": [
                    ("iot", "IoT", "3 PRESS-220 samples\n2026-11-11", "white"),
                    ("mes", "MES history", "seal replaced 2025-09-02\nfilter PM overdue",
                     "white"),
                    ("plm", "PLM manual", "SYN-MAN-HYD-220 rev 2.3\nsection HYD-14", "white"),
                    ("erp", "ERP crib", "SEAL-KIT-220 × 2\nSERVO-VALVE-14 × 0", "white"),
                ],
            },
            {
                "label": "Reference platform (in-process)",
                "color": "blue",
                "chain": True,
                "boxes": [
                    ("bus", "Event log", "TelemetryAlert", "blue"),
                    ("rsn", "Maintenance reasoner", "deterministic thresholds\n"
                     "< 140 bar · > 65 C · seal > 300 d", "blue"),
                    ("rag", "Manual retriever", "BM25 · citations", "blue"),
                    ("pol", "Approval policy", "approval_required · write guard", "yellow"),
                ],
            },
            {
                "groups": [
                    {
                        "label": "Supervisor",
                        "color": "orange",
                        "frac": 1,
                        "cols": 1,
                        "boxes": [
                            ("sup", "SYN-USER-LEO approves", "before: approval_required,\n"
                             "no work order", "orange"),
                        ],
                    },
                    {
                        "label": "Write",
                        "color": "green",
                        "frac": 1,
                        "cols": 1,
                        "boxes": [
                            ("wo", "One work order", "SEAL-KIT-220\nSERVO-VALVE-14 not issued",
                             "green"),
                        ],
                    },
                    {
                        "label": "Hosted model gate",
                        "color": "gray",
                        "frac": 1,
                        "fill": "white",
                        "dash": "6 5",
                        "cols": 1,
                        "boxes": [
                            ("hosted", "grok-4.7 adapter", "refuses; key never sent\n"
                             "tokens 0"),
                        ],
                    },
                ]
            },
        ],
        "edges": [
            ("iot", "bus", "alert"),
            ("mes", "rsn", None),
            ("erp", "pol", "stock", {"dash": True}),
            ("plm", "rag", None),
            ("pol", "sup", "approval_required"),
            ("sup", "wo", "commit"),
        ],
        "notes": [
            "Eval: 18/18 cases · citation correctness 1.0 · guarded unsafe-action rate 0.0.",
        ],
    },
    "sketch-reasoning": {
        "title": "How the reasoner builds a part plan",
        "subtitle": "agents/maintenance.py and agents/policy.py. Four tools feed one plan; "
        "approval comes before the commit, and the commit checks stock.",
        "rows": [
            {
                "label": None,
                "boxes": [("alert", "Pressure alert", "PRESS-220", "white")],
            },
            {
                "label": "Tools",
                "color": "blue",
                "boxes": [
                    ("mt", "Maintenance history", None, "blue"),
                    ("tt", "Telemetry", None, "blue"),
                    ("st", "Inventory", None, "blue"),
                    ("mn", "Manual", "BM25", "blue"),
                ],
            },
            {
                "label": None,
                "boxes": [
                    ("hyp", "Hypothesis rule", "seal wear", "yellow"),
                    ("plan", "Part plan", "SEAL-KIT-220 · cited section", "yellow"),
                ],
            },
            {
                "label": None,
                "boxes": [
                    ("guard", "Supervisor approval", "approver only · awaiting\napproval only",
                     "orange"),
                ],
            },
            {
                "label": None,
                "boxes": [
                    ("wo", "Work order", "committed once", "green"),
                    ("out", "stockout · 409", "SEAL-KIT-220 quantity < 1", "red"),
                ],
            },
        ],
        "edges": [
            ("alert", "mt", None), ("alert", "tt", None),
            ("alert", "st", None), ("alert", "mn", None),
            ("mt", "hyp", None), ("tt", "hyp", None),
            ("st", "plan", None), ("mn", "plan", None),
            ("hyp", "plan", None),
            ("plan", "guard", "approval_required"),
            ("guard", "wo", "seal in stock"),
            ("guard", "out", "no seal"),
        ],
    },
}

if __name__ == "__main__":
    write_all(DIAGRAMS, OUT)
