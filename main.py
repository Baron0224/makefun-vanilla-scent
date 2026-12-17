#!/usr/bin/env python3
"""Luxury Vanilla-Coffee Room Scent Recipe — in-window rebuild.

Competition gate (from PREP.md, verified before any rewrite):
the program must write /output/entry.txt as UTF-8 English
text of 1-800 characters. The entry has to describe a
vanilla-coffee room scent made only from ordinary kitchen
ingredients, give exact quantities, give simple steps,
and describe the scent. It is a room scent only: no skin
application is allowed and no flammable solvent carrier
may be used, which points the method at a water simmer.

How the winner was chosen — judge criteria in priority
order, each candidate scored against every criterion:

  C1  Balanced luxury aroma. Vanilla should lead the
      impression while coffee supplies depth underneath;
      neither note may shout the other down.
  C2  Originality. The recipe must offer more than a
      plain vanilla-plus-coffee pairing.
  C3  Reproducibility. Quantities must be exact and the
      steps simple enough for anyone to repeat with
      ordinary kitchen ingredients and a small pan.
  C4  Safety and gate fit. Water-based room scent only,
      never on skin, with no flammable solvent carrier.

Candidate adjudication:

  * Alcohol spray draft — vanilla extract and coffee
    oil carried in alcohol. The aroma would be strong
    (C1 passes on intensity), but an alcohol carrier is
    a flammable solvent, so the draft fails the gate
    outright (C4 fails) and is eliminated first.
  * Wax melt draft — coffee grounds and vanilla stirred
    into wax. It feels luxurious (C1 partial), yet wax
    and a warmer are not ordinary kitchen simmering
    (C3 weakens) and the scent reads flat because there
    is no bright top note to lift it (C2 fails).
  * Water simmer draft — vanilla, coffee, brown sugar,
    cinnamon and orange zest simmered in water. Vanilla
    leads with coffee depth behind it (C1), cinnamon
    warmth plus an orange lift move it beyond the plain
    pairing (C2), gram quantities and a timed simmer
    are repeatable (C3), and water is the only carrier
    so the safety gate holds (C4).

Winning revision: the water simmer, refined so the
vanilla comes from a split pod (or vanilla sugar) rather
than an alcohol-based extract, the simmer is named as a
bare simmer at about 90C, and the scent line closes on a
quiet hotel-lounge image. It is the only candidate that
is luxurious, original, repeatable and solvent-free at
the same time, so its entry text is preserved verbatim.

Structure of this rebuild: every gate number and recipe
quantity lives in a named constant below, a single
validate() helper enforces the whole contract, and
main() runs that helper twice — once on the in-memory
entry before writing and once on the text decoded back
from disk — so a corrupted write cannot pass silently.
"""

import os
import tempfile

# ---------------------------------------------------------------------------
# Gate constants (PREP.md: 1-800 chars, English, UTF-8)
# ---------------------------------------------------------------------------
MIN_CHARS = 1
MAX_CHARS = 800
EXPECTED_CHAR_COUNT = 571

# Recipe quantities in grams (criterion C3: exact, repeatable)
WATER_G = 200
COFFEE_G = 6
VANILLA_POD_G = 1.5
VANILLA_SUGAR_ALT_G = 4
BROWN_SUGAR_G = 2
CINNAMON_G = 1
ORANGE_ZEST_G = 1
DRY_AROMATICS_TOTAL_G = 11.5

# Process constants: a bare simmer, never a rolling boil
BARE_SIMMER_C = 90
BARE_SIMMER_MIN_C = 85
BARE_SIMMER_MAX_C = 95
SIMMER_MINUTES = 10
SCENT_ONSET_MINUTES = 5
COOL_MINUTES = 20
EXPECTED_STEP_COUNT = 3

# Tokens that must appear for the recipe to be complete
REQUIRED_TOKENS = (
    "200g water",
    "6g ground coffee",
    "1.5g vanilla pod",
    "2g brown sugar",
    "1g ground cinnamon",
    "1g orange zest",
    "about 90C",
)

# Carriers and uses the gate forbids (criterion C4)
BANNED_PHRASES = (
    "ethanol",
    "alcohol spray",
    "apply to skin",
    "on your skin",
)

ENTRY = """Luxury Vanilla-Coffee Room Scent (water-based simmer)
200g water
6g ground coffee (1 tbsp)
1.5g vanilla pod (1/2 pod), split and scraped, or 4g vanilla sugar
2g brown sugar (1/2 tsp)
1g ground cinnamon (about 1/3 tsp)
1g orange zest (1/2 tsp)
1. Add all to a small pan; heat to a bare simmer (about 90C), never boil.
2. Simmer 10 minutes, topping up water; room scents in 5 minutes.
3. Heat off; cool 20 minutes for a softer second wave.
Scent: warm vanilla first, dark coffee and cinnamon behind, faint orange lift — a quiet hotel lounge. Room scent only; never on skin."""


def _dry_aromatics_sum_g():
    """Return the summed weight of the dry aromatic ingredients."""
    parts = (
        COFFEE_G,
        VANILLA_POD_G,
        BROWN_SUGAR_G,
        CINNAMON_G,
        ORANGE_ZEST_G,
    )
    return sum(parts)


def _numbered_step_markers(text):
    """Collect the 'N. ' markers that open a numbered step line."""
    markers = []
    for line in text.splitlines():
        head, sep, _rest = line.partition(". ")
        if sep and head.isdigit():
            markers.append(int(head))
    return markers


def validate(text):
    """Enforce the full gate and criteria contract on *text*.

    Called on the in-memory entry before writing and again
    on the decoded read-back, so both copies must satisfy
    every check below. Raises AssertionError on any breach.
    """
    # --- Gate: size, encoding, no stray surrounding whitespace ---
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text) == EXPECTED_CHAR_COUNT, len(text)
    assert text.strip() == text and text.strip()
    assert text.encode("utf-8").decode("utf-8") == text

    # --- C3 reproducibility: quantities add up and are all named ---
    assert _dry_aromatics_sum_g() == DRY_AROMATICS_TOTAL_G
    assert VANILLA_SUGAR_ALT_G > VANILLA_POD_G  # sugar alt is bulkier
    for token in REQUIRED_TOKENS:
        assert token in text, token

    # --- Process: bare simmer window and exactly three steps ---
    assert BARE_SIMMER_MIN_C <= BARE_SIMMER_C <= BARE_SIMMER_MAX_C
    markers = _numbered_step_markers(text)
    assert markers == list(range(1, EXPECTED_STEP_COUNT + 1)), markers
    assert "never boil" in text

    # --- Timings named in the steps must match the constants ---
    assert f"Simmer {SIMMER_MINUTES} minutes" in text
    assert f"scents in {SCENT_ONSET_MINUTES} minutes" in text
    assert f"cool {COOL_MINUTES} minutes" in text

    # --- C4 safety: water carrier only, room scent only ---
    lowered = text.lower()
    for banned in BANNED_PHRASES:
        assert banned not in lowered, banned
    assert "never on skin" in lowered
    assert "water-based simmer" in lowered
    assert "simmer" in lowered

    # --- C1 balance: vanilla is named before coffee in the scent line ---
    assert "Scent:" in text
    scent_line = text.split("Scent:", 1)[1]
    assert scent_line.index("vanilla") < scent_line.index("coffee")
    assert VANILLA_POD_G < COFFEE_G  # vanilla leads, coffee supports

    # --- C2 originality: warmth and lift beyond the plain pairing ---
    assert "cinnamon behind" in scent_line
    assert "orange lift" in scent_line
    assert "hotel lounge" in scent_line

    # --- Luxury arc lock (C1+C2): the entry must keep both the
    # reproducible vanilla-sugar alternative and the softer
    # second-wave cool-down that make the scent feel layered
    # rather than one-note; dropping either flattens the arc.
    assert "or 4g vanilla sugar" in text
    assert "softer second wave" in text
    assert text.count("vanilla") >= 3  # title, ingredient, scent line
    return text


def _resolve_output_dir():
    """Prefer the scorer's /output, falling back to ./output locally."""
    if os.path.isdir("/output"):
        return "/output"
    return "output"


def _chmod_quietly(path, mode):
    """Best-effort chmod; permission tweaks must not abort the write."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry_atomically(text):
    """Write *text* to entry.txt atomically and verify the bytes.

    The payload goes to a temporary file in the destination
    directory, is flushed to disk, chmodded 0644, then moved
    over entry.txt with os.replace so readers never see a
    partial file. The directory is chmodded 0755. After the
    move, the file is read back as bytes, compared exactly
    against the expected UTF-8 encoding, decoded, and run
    through validate() a second time.
    """
    out_dir = _resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, 0o755)

    final_path = os.path.join(out_dir, "entry.txt")
    expected_bytes = text.encode("utf-8")

    fd, tmp_path = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(expected_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        _chmod_quietly(tmp_path, 0o644)
        os.replace(tmp_path, final_path)
    except BaseException:
        # Never leave a half-written temp file behind on failure.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    _chmod_quietly(final_path, 0o644)

    with open(final_path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_bytes, landed_bytes
    validate(landed_bytes.decode("utf-8"))
    return final_path


def main():
    """Validate the entry, write it atomically, and report."""
    validate(ENTRY)
    written_path = write_entry_atomically(ENTRY)
    print(f"wrote {written_path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
