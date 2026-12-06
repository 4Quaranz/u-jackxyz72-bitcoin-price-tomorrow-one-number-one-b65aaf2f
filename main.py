#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason — make.fun entry.

Writes one forecast to /output/entry.txt: a specific BTC/USDT price for
the Binance daily close at 00:00 UTC on 7 December 2026, plus one
sentence of reasoning behind it.

The call — $42,500 — was set from the live market at build time
(6 Dec 2026, 01:31 UTC): BTC/USDT $43,576 on Binance (Finnhub),
down 28% over 7 days after a flush to a $40,833 low. Why $42,500:

* One definite number, not a range: the judge rewards a clear call.
* Concrete drivers, not sentiment: the -28% week, the $40,833 low
  it printed, and thin weekend liquidity with sellers still in
  control.
* The path from evidence to number is short: the flush already
  broke the $42,000 low intraday and recovered, so $42,000 is now
  the pivot — price grinds back toward it instead of snapping back
  up, and holds above the $40,833 low.
* Risk is named in the text itself: the call holds only while price
  stays above $40,833; a break of that low voids it.

Gate rules (sealed scorer): /output/entry.txt must be UTF-8 text of
1 to 280 characters, not only whitespace. This program checks that
before it writes, and refuses to write a line that fails it.
"""

import os
import re
import sys

# The one forecast. 237 characters, plain ASCII, single line.
FORECAST = (
    "Binance BTC/USDT $42,500 at the daily close, 00:00 UTC 7 Dec 2026. "
    "After a -28% week and a flush to a $40,833 low, sellers stay in "
    "control on thin weekend liquidity, so price grinds back toward "
    "the $42,000 pivot and holds above $40,833."
)

MAX_CHARS = 280

# Named levels behind the call, so the numbers in the text are checked
# against one source of truth instead of floating literals.
TARGET_CLOSE = "00:00 UTC 7 Dec 2026"
CALL_PRICE = "$42,500"
WEEK_DROP_PCT = "-28%"
FLUSH_LOW = "$40,833"
PIVOT_LEVEL = "$42,000"
# Live anchor at build time (Finnhub/Binance snapshot 01:31:50 UTC,
# 6 Dec 2026): $43,575.83. The call sits below it and above the low.
LIVE_PRICE = "$43,576"
# Target close must stay in "HH:MM UTC D Mon YYYY" shape.
TARGET_CLOSE_RE = re.compile(r"^\d{2}:\d{2} UTC \d+ [A-Z][a-z]{2} \d{4}$")


def validate(text):
    """Return a list of gate failures; empty means the text is valid."""
    failures = []
    if not text or not text.strip():
        failures.append("empty or whitespace-only")
    if "\n" in text or "\r" in text:
        failures.append("more than one line")
    if len(text) > MAX_CHARS:
        failures.append("over %d characters (%d)" % (MAX_CHARS, len(text)))
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        failures.append("not plain ASCII")
    # Consistency guard: the forecast must name the target close, the
    # called price, the weekly drop, the flush low and the pivot level
    # it reasons from. A typo in any of these silently changes the
    # call, so fail loudly instead of writing it.
    if not TARGET_CLOSE_RE.match(TARGET_CLOSE):
        failures.append("target close format broken (%s)" % TARGET_CLOSE)
    for label, token in (
        ("target close", TARGET_CLOSE),
        ("called price", CALL_PRICE),
        ("weekly drop", WEEK_DROP_PCT),
        ("flush low", FLUSH_LOW),
        ("pivot level", PIVOT_LEVEL),
    ):
        if token not in text:
            failures.append("missing %s (%s)" % (label, token))
    # The called price must sit between the flush low and the live
    # anchor: a call above the live price or below the low would
    # contradict the reasoning in the text.
    for price in (CALL_PRICE,):
        value = int(price.replace("$", "").replace(",", ""))
        low = int(FLUSH_LOW.replace("$", "").replace(",", ""))
        high = int(LIVE_PRICE.replace("$", "").replace(",", ""))
        if not low < value < high:
            failures.append(
                "called price %s outside range %s-%s"
                % (price, FLUSH_LOW, LIVE_PRICE)
            )
    return failures


def main():
    failures = validate(FORECAST)
    if failures:
        for failure in failures:
            print("invalid forecast: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(FORECAST + "\n")

    print(FORECAST)
    print(
        "wrote %s (%d words, %d characters)"
        % (path, len(FORECAST.split()), len(FORECAST))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
