#!/usr/bin/env python3
"""Terminal breath pacer for the nlp-breathwork-coach plugin.

Run it yourself in a separate terminal window and follow the cues:

  python3 pacer.py box --rounds 6
  python3 pacer.py coherent --minutes 3
  python3 pacer.py --list

Stop at any time with Ctrl+C. Stop and breathe normally if you feel dizzy,
tingly or uncomfortable.
"""

import argparse
import sys
import time

# name: (description, [(cue, seconds), ...], default rounds)
PROTOCOLS = {
    "sigh": ("Physiological sigh: double inhale, long exhale",
             [("Inhale through the nose", 2.5), ("Top-up inhale", 1), ("Long exhale through the mouth", 6)], 5),
    "exhale": ("Extended exhale: in 4, out 7",
               [("Inhale", 4), ("Exhale slowly", 7)], 8),
    "coherent": ("Coherent breathing: about 5.5 breaths a minute",
                 [("Inhale", 5.5), ("Exhale", 5.5)], 11),
    "box": ("Box breathing: in 4, hold 4, out 4, hold 4",
            [("Inhale", 4), ("Hold", 4), ("Exhale", 4), ("Hold", 4)], 6),
    "478": ("4-7-8: in 4, hold 7, out 8",
            [("Inhale through the nose", 4), ("Hold", 7), ("Exhale through the mouth", 8)], 4),
    "nadi": ("Alternate-nostril breathing, no holds",
             [("Close right, inhale left", 4), ("Close left, exhale right", 4),
              ("Inhale right", 4), ("Close right, exhale left", 4)], 6),
    "aware": ("Breath awareness: no control, just notice",
              [("Notice the breath, without changing it", 10)], 6),
}

BAR = 30


def run_phase(cue, seconds, out=sys.stdout):
    """Show one phase with a filling bar and a countdown, in place."""
    start = time.monotonic()
    while True:
        elapsed = time.monotonic() - start
        if elapsed >= seconds:
            break
        filled = int(BAR * elapsed / seconds)
        left = seconds - elapsed
        out.write(f"\r  {cue:<40} [{'#' * filled}{'.' * (BAR - filled)}] {left:4.1f}s ")
        out.flush()
        time.sleep(0.1)
    out.write(f"\r  {cue:<40} [{'#' * BAR}]       \n")


def main(argv=None):
    p = argparse.ArgumentParser(description="Terminal breath pacer.")
    p.add_argument("protocol", nargs="?", choices=sorted(PROTOCOLS), help="protocol to run")
    p.add_argument("--rounds", type=int, help="number of rounds (default depends on protocol)")
    p.add_argument("--minutes", type=float, help="run for about this many minutes instead of a round count")
    p.add_argument("--list", action="store_true", help="list protocols and exit")
    a = p.parse_args(argv)

    if a.list or not a.protocol:
        for name, (desc, _, rounds) in PROTOCOLS.items():
            print(f"  {name:<9} {desc} (default {rounds} rounds)")
        return

    desc, phases, rounds = PROTOCOLS[a.protocol]
    if a.minutes:
        rounds = max(1, round(a.minutes * 60 / sum(s for _, s in phases)))
    elif a.rounds:
        rounds = a.rounds

    print(f"\n{desc}. {rounds} rounds. Ctrl+C to stop.")
    print("Stop and breathe normally if you feel dizzy, tingly or uncomfortable.\n")
    time.sleep(2)
    try:
        for i in range(1, rounds + 1):
            print(f" Round {i}/{rounds}")
            for cue, seconds in phases:
                run_phase(cue, seconds)
        print("\nDone. Breathe normally and notice how you feel.\n")
    except KeyboardInterrupt:
        print("\n\nStopped. Breathe normally.\n")


if __name__ == "__main__":
    main()
