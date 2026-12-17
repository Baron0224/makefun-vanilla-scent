#!/usr/bin/env python3
"""Luxury Vanilla-Coffee Room Scent Recipe (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-800
chars, in English: a vanilla-coffee room scent from
ordinary kitchen ingredients only, with exact quantities,
simple steps and a scent description. Room scent only:
no skin application, no flammable solvents; a water-based
simmer method.

Judge criteria, in order:
1. Balanced luxury aroma: vanilla leads, coffee gives
   depth, neither shouts the other down.
2. Originality: more than plain vanilla-plus-coffee.
3. Reproducibility: exact quantities and simple steps
   anyone can repeat with kitchen ingredients.
4. Safety and gate fit: water-based room scent only,
   never on skin, no flammable solvent carrier.

Candidates judged against the criteria:
- DRAFT A: vanilla extract and coffee oil in an alcohol
  spray. Strong scent (1) but an alcohol carrier is a
  flammable solvent, which the gate forbids (4).
- DRAFT B: coffee grounds and vanilla stirred into a
  wax melt. Luxury feel (1) but wax and a warmer are
  not ordinary kitchen simmering (3), and the scent
  reads flat with no top note (2).
- DRAFT C: a water simmer of vanilla, coffee, brown
  sugar, cinnamon and orange zest. Vanilla leads with
  coffee depth (1), cinnamon warmth and an orange lift
  make it original (2), grams and a 10-minute simmer
  are repeatable (3), and water is the only carrier (4).

WINNER (571 chars, 103 words): DRAFT C, revised to a
split vanilla pod (no alcohol-based extract), a named
90C bare simmer, and a hotel-lounge scent line. The
simmer pot is the only draft that is luxurious, original,
repeatable and solvent-free at the same time.
"""
import os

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


def main():
    assert 1 <= len(ENTRY) <= 800, len(ENTRY)
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # Exact quantities (criterion 3): dry aromatics sum to 11.5g.
    coffee_g, vanilla_g, sugar_g, cinnamon_g, zest_g = 6, 1.5, 2, 1, 1
    assert coffee_g + vanilla_g + sugar_g + cinnamon_g + zest_g == 11.5
    simmer_temp_c = 90
    assert 85 <= simmer_temp_c <= 95
    for token in ("200g water", "6g ground coffee", "1.5g vanilla pod",
                  "2g brown sugar", "1g ground cinnamon",
                  "1g orange zest", "about 90C"):
        assert token in ENTRY, token
    for n in (1, 2, 3):
        assert f"\n{n}. " in ENTRY, n
    assert "\n4. " not in ENTRY
    # Water-based room scent only, no solvent carrier (criterion 4):
    lowered = ENTRY.lower()
    for banned in ("ethanol", "alcohol spray", "apply to skin",
                   "on your skin"):
        assert banned not in lowered, banned
    assert "never on skin" in lowered
    assert "simmer" in lowered
    assert "Scent:" in ENTRY
    # Scent order and timing lock (criteria 1, 3): vanilla leads the
    # scent line, and the 10-minute simmer / 20-minute cool are named.
    scent_line = ENTRY.split("Scent:")[1]
    assert scent_line.index("vanilla") < scent_line.index("coffee")
    assert "Simmer 10 minutes" in ENTRY and "cool 20 minutes" in ENTRY
    assert vanilla_g < coffee_g  # vanilla leads, coffee supports
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
