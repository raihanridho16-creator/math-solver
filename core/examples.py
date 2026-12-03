"""Contoh soal wajib beserta hasil yang diharapkan (dipakai tombol & uji otomatis)."""

EXAMPLES = [
    {"id": 1, "kind": "linear", "a": "3",  "b": "-2", "op": "≥", "c": "4",  "expected": "[2, ∞)"},
    {"id": 2, "kind": "abs",    "a": "1",  "b": "-2", "op": "<", "c": "3",  "expected": "(-1, 5)"},
    {"id": 3, "kind": "abs",    "a": "2",  "b": "1",  "op": "≥", "c": "5",  "expected": "(-∞, -3] ∪ [2, ∞)"},
    {"id": 4, "kind": "abs",    "a": "1",  "b": "1",  "op": "<", "c": "-2", "expected": "∅"},
    {"id": 5, "kind": "abs",    "a": "1",  "b": "1",  "op": "≥", "c": "-2", "expected": "ℝ"},
    {"id": 6, "kind": "linear", "a": "-2", "b": "4",  "op": ">", "c": "0",  "expected": "(-∞, 2)"},
]
