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
    "The first Boardroom scenario, all five rounds",
    "The whole Casebook, the weekly Boardroom Call and the 90-day plan",
    "Second opinions, listening and your readiness profile",
]
PAID = [
    "Every module of all eleven programs",
    "All four Boardroom scenarios",
    "The final examinations",
    "Certificates from our own Institute (not accredited, not a degree)",
]
PRICE = 149
CAPS = {}
FREE_CAPS = {}
