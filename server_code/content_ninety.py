"""First 90 days, the checklists (2026-12-27): meetings to hold, numbers to know and decisions to make, for each role.

These are the app's own suggestions (the page says so), next to the 13 weeks of steps in content_transition.py, which have sources.
Item: (id, week by which, text, why). ids are stored in transitions.extras with the member's tick and private note: never rename one.
Meetings also go into the calendar file (Transition.transition_calendar).
"""

MEETINGS_ALL: list = [
    ("m-boss", 1, "The person you report to: what does success look like after 90 days, and after a year?", "Write the answer down and send it back to them. You will find out where you misheard."),
    ("m-team", 1, "Each person who reports to you, one hour alone, the same five questions for all.", "The same questions make the answers comparable."),
    ("m-quiet", 2, "The person everybody mentions and nobody introduced.", "Influence and the org chart are two different drawings."),
    ("m-customer", 3, "Three customers, without the account manager in the room.", "They will tell you in ten minutes what a report hides for a quarter."),
    ("m-leaver", 4, "Somebody good who left in the last year.", "They have no reason left to be polite."),
    ("m-back", 9, "Your boss again, with what you found and what you changed your mind about.", "Changing your mind out loud in week 9 costs nothing. In month 9 it does."),
]
DECISIONS_ALL: list = [
    ("d-keep", 4, "What you will leave exactly as it is, and tell people so.", "Everyone is waiting to hear what you will break."),
    ("d-team", 8, "Who on your team is in the right job, and who isn't.", "Most new leaders decide this late and say afterwards that they knew in week six."),
    ("d-stop", 10, "One thing the company stops doing.", "New priorities without an end to old ones are only extra work."),
]
ROLES: dict = {
    "ceo": {
        "meetings": [("m-ceo-chair", 1, "The chair, alone: what worries you that you wouldn't put in writing?", "The board hired you to solve something. Hear them say what it is."),
                     ("m-ceo-cfo", 1, "The finance chief: how many months of cash, and what could shorten that?", "Everything else you plan depends on this answer."),
                     ("m-ceo-directors", 5, "Every other director, one by one, before your first full board meeting.", "A board that meets you together has already talked about you apart.")],
        "numbers": [("n-ceo-cash", 1, "Months of cash at today's spending", "The one number that sets your speed."), ("n-ceo-top", 2, "Share of revenue from the five largest customers", "You will call one of them in a crisis."),
                    ("n-ceo-loss", 3, "Customers lost in the last twelve months, and the top reason", "Growth hides it, until it doesn't."), ("n-ceo-unit", 4, "Profit by product or business line", "Something is paying for something else. Know which."),
                    ("n-ceo-people", 5, "How many of your best people left last year", "Ask for names, not a percentage."), ("n-ceo-promise", 6, "What was promised to the board or to investors for this year", "You own that promise from day one.")],
        "decisions": [("d-ceo-direction", 11, "The two or three things that matter this year.", "If you name seven, you have named none."), ("d-ceo-rhythm", 6, "Which meetings run the company, and who sits in them.", "How you meet is how you will decide."),
                      ("d-ceo-board", 12, "What you ask the board to decide, and what you only report.", "A board that decides nothing starts to manage.")],
    },
    "cfo": {
        "meetings": [("m-cfo-audit", 2, "The auditors: what did you nearly write down last year?", "The best findings never reach the letter."), ("m-cfo-bank", 3, "Your main bank or lender: how do you see us?", "Meet them before you need them."),
                     ("m-cfo-line", 4, "The heads of the three largest budgets: what do you never get from finance?", "Finance is a service before it is a control.")],
        "numbers": [("n-cfo-weeks", 1, "Cash for the next 13 weeks, week by week", "If this forecast doesn't exist, build it first."), ("n-cfo-limit", 2, "How far you are from every limit in the loan agreements", "Know the distance before a bad month."),
                    ("n-cfo-close", 3, "Days to close a month, and how often it is corrected afterwards", "Slow and wrong are two problems. Find out which one you have."), ("n-cfo-days", 4, "Days until customers pay, and until you pay suppliers", "The gap is money you are lending."),
                    ("n-cfo-forecast", 5, "The last four forecasts next to what happened", "This shows who guesses kindly."), ("n-cfo-oneoff", 6, "Every adjustment between reported and adjusted profit", "One that returns each year is not one-off.")],
        "decisions": [("d-cfo-control", 5, "Who runs the monthly books, so that you don't.", "You can't look forward with both hands in the ledger."), ("d-cfo-report", 7, "The one page of figures the leaders see every month.", "Forty figures are the same as none."),
                      ("d-cfo-rule", 9, "The test every new spending request has to pass.", "Agree the rule before you see the request.")],
    },
    "coo": {
        "meetings": [("m-coo-floor", 1, "A full shift where the work is done, without a tour.", "A tour shows you what was swept."), ("m-coo-ceo", 1, "The CEO: which decisions are mine, which are yours, which are ours?", "Write it down. You will both need it in month two."),
                     ("m-coo-supplier", 4, "Your three most important suppliers.", "They know your peaks and your excuses.")],
        "numbers": [("n-coo-time", 1, "Deliveries on time, counted the way the customer counts", "Many companies count from the date they changed."), ("n-coo-cost", 3, "Cost of one order, one visit or one unit", "Total cost tells you nothing about the work."),
                    ("n-coo-again", 4, "How much work is done twice", "Rework is the cheapest place to find money."), ("n-coo-safe", 2, "Accidents and near misses in the last twelve months", "Zero near misses means nobody reports them."),
                    ("n-coo-full", 5, "How full your busiest site or team is", "Above about 85%, every small problem becomes a queue."), ("n-coo-single", 6, "Places where one person or one machine stops everything", "Count them. Then cover the first one.")],
        "decisions": [("d-coo-review", 3, "The weekly review: same day, same figures, same people.", "Rhythm comes before targets."), ("d-coo-fix", 6, "The one bottleneck everybody works on first.", "Improving anything else only grows the pile in front of it."),
                      ("d-coo-peak", 11, "How you will get through the next peak.", "It has a date already.")],
    },
    "chro": {
        "meetings": [("m-chro-ceo", 1, "The CEO: which three jobs decide whether the plan works?", "Everything you do for people starts with those three."), ("m-chro-reps", 3, "Staff representatives or the longest-serving people on each site.", "They remember every promise the company made."),
                     ("m-chro-new", 4, "Five people who joined in the last six months.", "They can still see what everyone else has stopped seeing.")],
        "numbers": [("n-chro-regret", 2, "People you wanted to keep who left, by manager", "It is rarely the company. It is often a manager."), ("n-chro-open", 2, "Key jobs that are empty, and for how long", "An empty chair is a decision somebody is not making."),
                    ("n-chro-next", 5, "Top jobs with somebody ready to step in now", "Now means within a month, not within a plan."), ("n-chro-pay", 6, "Pay gaps between people who do the same work", "Find them before somebody else does."),
                    ("n-chro-time", 4, "Days from an open job to a person who has started", "Ask where the days go."), ("n-chro-report", 3, "Complaints and hotline reports in the last year, by subject", "None at all is a bad sign.")],
        "decisions": [("d-chro-critical", 6, "The list of jobs that get special care.", "If everyone is critical, nobody is."), ("d-chro-manager", 9, "What happens to a manager who has results and loses people.", "Everybody is watching this one."),
                      ("d-chro-bench", 12, "Who follows whom in the ten most important jobs.", "It is the board's question. Bring the answer first.")],
    },
    "tech": {
        "meetings": [("m-tech-night", 2, "The people who are called at night when something breaks.", "They have the real list of what needs replacing."), ("m-tech-sales", 3, "Sales and service: what did we promise that technology can't do?", "You are already late on something nobody told you about."),
                     ("m-tech-vendor", 5, "The two suppliers you could not leave within a year.", "Know the contract dates before the meeting.")],
        "numbers": [("n-tech-down", 1, "Hours of downtime in the last year, and what they cost", "Turn hours into money. Then the board understands."), ("n-tech-restore", 2, "When a backup was last restored, and how long it took", "A backup nobody restored is a hope."),
                    ("n-tech-old", 4, "Systems no longer supported by their maker", "Each one is a date somebody else chose."), ("n-tech-ship", 5, "Days from finished work to customers using it", "Speed is mostly waiting."),
                    ("n-tech-access", 3, "Accounts of people who left that still work", "The quickest repair in your first month."), ("n-tech-one", 6, "Systems only one person understands", "Write the names next to them.")],
        "decisions": [("d-tech-risk", 6, "The three risks you bring to the board, in money and not in jargon.", "They can't weigh what they can't read."), ("d-tech-stop", 8, "Which projects stop.", "Most teams run twice what they can finish."),
                      ("d-tech-replace", 12, "The first old system to go, and the first piece of it.", "Piece by piece is how it works.")],
    },
    "cmo": {
        "meetings": [("m-cmo-lost", 2, "Five customers who left, and five who chose somebody else.", "They describe your brand better than any study."), ("m-cmo-sales", 2, "The two best sellers: what do you say that isn't in our material?", "That sentence is probably your message."),
                     ("m-cmo-cfo", 3, "The finance chief: how do you believe marketing earns money here?", "Agree on the sum before you argue about the budget.")],
        "numbers": [("n-cmo-cost", 2, "What it costs to win one customer, by channel", "The average hides the channel that burns money."), ("n-cmo-worth", 3, "What a customer brings before they leave", "Without it, the cost of winning one means nothing."),
                    ("n-cmo-leave", 3, "Customers who leave each month, and after how long", "The month they leave tells you why."), ("n-cmo-price", 5, "Share of sales made at a discount", "This is your real price."),
                    ("n-cmo-known", 6, "How many people in your market know the name without help", "Measure it once now, so you can show a change."), ("n-cmo-first", 4, "Where new customers first heard of you, in their own words", "Ask them. The tracking software doesn't know.")],
        "decisions": [("d-cmo-who", 6, "Whom you are not for.", "A brand for everybody is remembered by nobody."), ("d-cmo-mix", 9, "How much goes to the brand and how much to this month's sales.", "Decide it once a year, not in every bad week."),
                      ("d-cmo-measure", 7, "The one figure marketing is judged by.", "Agree it with the finance chief before the year ends.")],
    },
}


def lists_for(role):
    """{"meetings": [...], "numbers": [...], "decisions": [...]}, each in week order."""
    r = ROLES[role]
    return {"meetings": sorted(MEETINGS_ALL + r["meetings"], key=lambda x: x[1]), "numbers": sorted(r["numbers"], key=lambda x: x[1]),
            "decisions": sorted(DECISIONS_ALL + r["decisions"], key=lambda x: x[1])}
