"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Written by tools/lifetime_rollout.py from APP_MAKER/money/lifetime/plan.json; edit freely afterwards.
"""
APP_NAME = "C-Suite Coach"
FREE = [
    "The first module of every program, with its drills and challenge",
    "The first Boardroom scenario, two hostile directors and four statements to read",
    "The whole Casebook, the weekly decision and the 90-day plan",
    "Board memos, your own private cases, peer groups and your skill record",
    "Coaching one client at a time",
]
PAID = [
    "212 recordings: the course read aloud, 9 hours",
    "Every module of all eleven programs",
    "All four Boardroom scenarios, eight hostile directors and twelve statements",
    "The final examinations",
    "Coaching up to 40 clients, who can open the cases you give them",
    "Certificates from our own Institute (not accredited, not a degree)",
]
PRICE = 149
CAPS = {}
FREE_CAPS = {}
