# Built-ins
import math
from pathlib import Path

# Third-party imports
import pandas as pd
import numpy as np

# Helpers

def to_seconds(t, scale=1000):
    t = np.asarray(t.astype(int))
    t = (t - t[0]) / scale
    return t

def round_to_nearest_odd(n):
    ceil = math.ceil(n)
    floor = math.floor(n)

    if ceil % 2 != 0:
        return ceil
    else:
        return floor


def normalize_condition(label):
    """Map existing VR/EyeLink labels to two conditions (withCorrection or withoutCorrection).

    Return None for archive, duplicate-copy, or bad-data labels so callers
    can skip those records.
    """
    label = " ".join(str(label).strip().lower().split())

    # Exclude records that should not enter the comparison.
    if label == "archive" or "copy" in label or "bad data" in label:
        return None

    # VR folder names, e.g. annikaWithGlasses / annikaWithoutGlasses.
    compact = label.replace(" ", "")
    if compact.endswith("withoutglasses"):
        return "withoutCorrection"
    if compact.endswith("withglasses"):
        return "withCorrection"

    # Remove EyeLink stimulus prefixes and redundant VR-comparison words.
    for prefix in ("directional dots ", "directional dots"):
        if label.startswith(prefix):
            label = label[len(prefix):].strip()
            break
    if label.startswith("vr comparison"):
        label = label[len("vr comparison"):].strip()

    if label in ("without correction", "no correction", ""):
        return "withoutCorrection"
    if label in ("with correction", "correction", "correction - glasses",
                 "correction - contacts", "soft contacts"):
        return "withCorrection"

    raise ValueError(f"Unrecognized condition: {label!r}")

def print_keys(d, indent=0):
    for key, value in d.items():
        print("    " * indent + str(key))
        if isinstance(value, dict):
            print_keys(value, indent + 1)