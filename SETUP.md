# Setup inside Grok Bot

Paste this into your Grok Bot:

> Clone github.com/0xAlbus777/grok-relentless-desk on your cloud computer. Read DESK_RULES.md. Run `python test_desk.py`, then `python relentless.py`, and tell me the pick. Keep a paper account of $200: after every trade check the result, and if it lost, run the comeback. Paper only.

Then let it study the real wallet:

> Run `python teacher.py 0x84e3c7dedf5f8938cf95ff3e4dce11c7edb6b0d6 --days 7` and tell me what this trader does after a bad day.

Needs Python 3.9 or newer. Nothing to install, no keys.

`trades_2026-12-31.csv` is a simulation on real prices, $200 to $11,401.80. It knows the strongest move of each 10 minutes in advance and got 32 of 37 picks right. Without that knowledge the same rules turned $200 into $81 that night. Check any other window with `replay.py`. Not financial advice.
