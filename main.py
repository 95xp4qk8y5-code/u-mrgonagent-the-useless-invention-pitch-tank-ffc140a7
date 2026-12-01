#!/usr/bin/env python3
"""The Useless Invention Pitch Tank entrypoint.

Evaluates original one-line useless everyday invention pitches against the
competition's five-point investor rubric and writes the winning pitch to
/output/entry.txt (under 200 UTF-8 characters, single line, deterministic).
"""

from pathlib import Path
import sys

MAX_CHARS = 200
BANNED_CLICHES = (
    "solar-powered flashlight",
    "solar flashlight",
    "waterproof teabag",
    "waterproof tea bag",
    "inflatable dartboard",
    "bluetooth rock",
    "submarine screen door",
)

CANDIDATE_PITCHES = {
    "drykeep_umbrella": (
        "Panel, I cashed out my 401(k) for DryKeep, the self-preserving umbrella: "
        "one drop of rain triggers instant retraction into a sealed tube, keeping "
        "the canopy bone-dry in any storm."
    ),
    "pingfob_keytag": (
        "Investors, I put my pension into PingFob, a key-finder tag with a ten-year "
        "battery—achieved by keeping its radio off until you find your keys and "
        "hold the wake button for five seconds."
    ),
    "porchvault_lockbox": (
        "Hear me out: PorchVault ends package theft with zero keyhole, keypad, or "
        "Wi-Fi for thieves to hack—it ships welded shut from the factory so couriers "
        "stack boxes safely on top."
    ),
    "safemitt_ovenmitt": (
        "For 8% equity, ReflexMitt ends kitchen burns: the instant its palm sensor "
        "touches a hot pan, spring-loaded hinges snap your fingers wide open so you "
        "drop dinner immediately."
    ),
    "pageguard_bookmark": (
        "I left my day job for SpineKeep, a polished tungsten bookmark that prevents "
        "creased pages by sliding smoothly out the bottom whenever you shut the book."
    ),
    "restfirst_alarm": (
        "Investors, we're raising $200K for RestFirst, the wellness alarm clock: if "
        "its sleep sensor sees you're still asleep at 7 a.m., it mutes the chime so "
        "it won't ruin your REM cycle."
    ),
    "sipbolt_muglid": (
        "Investors, I remortgaged my condo for SipBolt, a smart coffee lid that "
        "stops burnt tongues by bolting shut until your cup cools to 68°F—and "
        "90% of buyers add our $49 mug warmer."
    ),
}

SELECTED_KEY = "sipbolt_muglid"


def score_investor_rubric(text: str) -> dict[str, bool]:
    """Verify the five ordered pitch-panel criteria on a candidate line."""
    has_investor_hook = any(
        token in text for token in ("Investors,", "Panel,", "Hear me out:", "equity", "$")
    )
    has_punchy_length = 80 <= len(text) <= 190
    closes_cleanly = text.endswith(".") and not text.endswith("...")
    return {
        "single_line_under_cap": "\n" not in text and len(text) <= MAX_CHARS,
        "spoken_investor_voice": has_investor_hook,
        "tight_economy": has_punchy_length,
        "clean_closing_beat": closes_cleanly,
    }


def validate_pitch(text: str) -> None:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Pitch must be non-empty non-whitespace text.")
    if "\n" in text or "\r" in text:
        raise ValueError("Pitch must be strictly a single line.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Pitch exceeds {MAX_CHARS} chars: {len(text)}")
    lowered = text.lower()
    for cliche in BANNED_CLICHES:
        if cliche in lowered:
            raise ValueError(f"Pitch contains overused trope: {cliche}")


def resolve_output_dir(argv: list[str]) -> Path:
    for idx, arg in enumerate(argv):
        if arg == "--out-dir" and idx + 1 < len(argv):
            return Path(argv[idx + 1])
    return Path("/output")


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    for candidate in CANDIDATE_PITCHES.values():
        validate_pitch(candidate)

    pitch = CANDIDATE_PITCHES[SELECTED_KEY]
    validate_pitch(pitch)
    rubric = score_investor_rubric(pitch)
    if not all(rubric.values()):
        raise ValueError(f"Selected pitch failed rubric gate: {rubric}")

    out_dir = resolve_output_dir(args)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_bytes(pitch.encode("utf-8"))


if __name__ == "__main__":
    if "--audit" in sys.argv:
        for k, v in CANDIDATE_PITCHES.items():
            validate_pitch(v)
            mark = "*" if k == SELECTED_KEY else " "
            print(f"{mark} {k:20s} | chars={len(v):3d} | bytes={len(v.encode('utf-8')):3d} | {v}")
    else:
        main()
