"""Worked examples for the modules written before 2026-11-28 (one per module, keyed by module id).

Curriculum._add_track attaches EXAMPLES[module_id] as the module's "example" unless the module has its own.
Each example applies the module's method step by step to a fictional company with round numbers; real facts stay in
the briefings and the Casebook. Format: {"title", "setup", "steps": [..], "result"}.
"""

EXAMPLES = {
    # ------------------------------------------------------------------ Executive Foundations
    "core-decide": {
        "title": "Sorting five decisions into one-way and two-way doors",
        "setup": "The fictional CEO of a 600-person software company has five decisions waiting: rename a product tier, close an office in another country, change the expense policy, acquire a small competitor, and trial a four-day week in one team.",
        "steps": [
            "Ask of each: if we're wrong, can we walk back through the door quickly and cheaply?",
            "Two-way doors: the tier name, the expense policy and the one-team trial can all be reversed within a quarter. Delegate each to one owner with a deadline this week.",
            "One-way doors: closing the office (people, leases, local law) and the acquisition (price paid, integration) are hard to reverse. Give these more time, more voices and a clear decision date.",
            "For the one-way doors, list what you'd need to know to be about 70% confident, and get only that.",
            "Decide, announce, and invite dissent before the decision; afterwards, ask everyone to disagree and commit.",
        ],
        "result": "Three decisions are made in days instead of waiting for the monthly executive meeting, and the two that deserve care get it.",
    },
    "core-direction": {
        "title": "The outsider test on a business portfolio",
        "setup": "A fictional industrial group has three units: pumps (growing, high margins), metal castings (flat, low margins, the founder's original business) and a services start-up (small, fast-growing). The plan gives each a 5% budget increase.",
        "steps": [
            "Ask Grove's question: if we were replaced by a new team tomorrow, what would they do?",
            "Look at each unit as an outsider would: market growth, our position, returns on capital and what the business needs to win.",
            "An outsider would probably sell or shrink castings, invest heavily in pumps and give services enough to prove itself.",
            "Write the bold choices down, including what stops: no new capital for castings; pumps' budget up 25%; services funded for 18 months against clear milestones.",
            "Test the plan against where the market is going, not against this year's profit, and explain what you're giving up.",
        ],
        "result": "Spreading money evenly protected the past. The new plan makes a few specific choices, and says clearly what the group will stop doing.",
    },
    "core-leaders": {
        "title": "Making it safe to report red",
        "setup": "The fictional COO of a retailer runs a weekly review where every project shows green, yet two store openings are already months late.",
        "steps": [
            "Name the problem in the meeting: 'Our charts say everything is fine, and we know it isn't.'",
            "State the rule: red is information, not failure. Hiding a red is the only mistake.",
            "When the first leader shows a red, thank them in front of everyone and ask the room who can help.",
            "Follow up: the person who showed red gets support and resources, not blame, and that is visible to all.",
            "Watch your own reactions for a month: one sharp comment undoes ten thank-yous.",
        ],
        "result": "Within a few weeks the charts show the real picture, and problems surface while there is still time to fix them.",
    },
    "core-board": {
        "title": "Taking bad news to the board",
        "setup": "The fictional CEO of a medical-supplies company learns ten days before a board meeting that a major customer will not renew, cutting next year's revenue by 12%.",
        "steps": [
            "Call the chair within a day: the facts, what you know and don't know, and when you'll have a plan.",
            "Put it at the top of the board paper, not in the appendix: the impact, the cause and the options.",
            "Bring options, not just the problem: replace the revenue, cut costs, or a mix, with a recommendation.",
            "Ask the board for specific help, such as introductions to potential customers or a view on cost cuts.",
            "Offer an executive session so directors can discuss it without management in the room.",
        ],
        "result": "The board hears it early, from you, with a plan. Trust grows because there was no surprise.",
    },
    "core-stakeholders": {
        "title": "Sequencing a hard announcement",
        "setup": "A fictional bank is closing 40 branches. It must tell employees, customers, unions, local officials, regulators and the press.",
        "steps": [
            "Map who is affected and what each group cares about: jobs, access to cash, local services, market stability.",
            "Order it: regulators and unions where required by law first; then affected employees, in person, by their managers; then all staff; then customers and officials; then the press.",
            "Write each message in terms of what it means for that group: options for staff, nearest branch and services for customers.",
            "Announce one change at a time. Don't add a fee change or a new app to the same message.",
            "Prepare front-line staff with answers before customers start asking.",
        ],
        "result": "Nobody learns about their own job from the news, and the closure doesn't get tangled with other changes.",
    },
    "core-crisis": {
        "title": "Writing the four-part crisis update",
        "setup": "A fictional food company finds glass fragments in one batch of jam on a Thursday afternoon. It doesn't yet know how many jars are affected.",
        "steps": [
            "What we know: glass was found in jars from one batch, made on one date at one plant; two customers have reported it, no injuries.",
            "What we don't know yet: whether other batches are affected, and how it happened.",
            "What we're doing: recalling all jam made at that plant that week, stopping the line, and working with the food safety regulator.",
            "What customers should do: check the batch code, don't eat the product, return it for a full refund.",
            "When we'll update next: tomorrow at noon, and then daily until the investigation is complete.",
        ],
        "result": "The company acts before it has every fact, puts customers first and makes a promise it can keep: the next update.",
    },
    # ------------------------------------------------------------------ CEO
    "ceo-first100": {
        "title": "A first 100 days built on diagnosis",
        "setup": "A fictional new CEO joins a mid-sized logistics firm from outside. The board says growth has stalled; the previous CEO left after five years.",
        "steps": [
            "Diagnose the situation first (Watkins): is this a turnaround, a realignment or sustaining success? Interviews show margins are fine but growth has stalled: a realignment.",
            "Listen widely in the first 30 days: customers, front-line staff, the top 40 managers, the board, investors. Keep notes on patterns.",
            "Avoid the traps: don't criticise the predecessor, don't promise the board a target before you know the business.",
            "Days 30-60: decide on the top team. Two key roles need new people; start those searches now.",
            "Days 60-100: pick two early wins that show the direction (a stalled customer contract, a slow internal approval process) and present a plan with three priorities.",
        ],
        "result": "The CEO earns credibility by listening first, then moves decisively on the team and on visible wins.",
    },
    "ceo-capital": {
        "title": "Ranking five uses of $100 million",
        "setup": "A fictional manufacturer has $100m of spare cash. Options: a new plant (expected return 14%), an acquisition (8%), paying down debt costing 6%, a dividend increase, or a share buyback. Its cost of capital is 9%.",
        "steps": [
            "Judge each option by long-term value per share, not by size or headlines.",
            "The plant clears the cost of capital comfortably (14% against 9%): first call on the cash, if the forecast holds up to scrutiny.",
            "The acquisition, at 8%, is below the 9% hurdle: decline unless the price falls.",
            "Debt repayment earns a safe 6%: worth doing if leverage is high, otherwise below the hurdle.",
            "Buyback: worth it only if the shares trade below a sober estimate of their value; if not, return the surplus as a dividend.",
        ],
        "result": "The plant gets funded, the acquisition is declined at this price, and the remaining cash goes back to shareholders in the way that adds most value per share.",
    },
    "ceo-transform": {
        "title": "Changing the machinery, not just the message",
        "setup": "A fictional insurer wants to become 'customer-first'. Posters are up, but claims staff are still measured on handling time and cost per claim.",
        "steps": [
            "List what drives daily behaviour today: measures, bonuses, promotions, meeting agendas, approval rules.",
            "Find the contradictions: handling-time targets reward rushing customers off the phone.",
            "Change the measures: add first-contact resolution and customer satisfaction, and lower the weight on handling time.",
            "Change who gets promoted and what leaders talk about first in every meeting: customer cases, not costs.",
            "Make one symbolic move people can't miss, such as executives spending a day a month taking calls.",
        ],
        "result": "The slogan becomes believable because the system that shapes behaviour now points the same way.",
    },
    # ------------------------------------------------------------------ CFO
    "cfo-faces": {
        "title": "From 'no' to catalyst",
        "setup": "The fictional head of sales asks the CFO to approve $3m for a new sales team in a new region. The CFO's first instinct is to say the budget is closed.",
        "steps": [
            "Switch from steward to catalyst: ask 'what has to be true for this to work?'",
            "Together, list the assumptions: hiring six reps in three months, each reaching quota within nine months, a win rate similar to the home market.",
            "Ask how you'll know early if it isn't working: pipeline per rep at month four, first deals by month six.",
            "Ask what you'd stop to fund it: a lower-return marketing programme frees half the money.",
            "Approve in stages: $1.5m now, the rest when the month-four pipeline target is met.",
        ],
        "result": "The CFO turns a 'no' into a better decision, with clear tests and a way out, and sales sees finance as a partner.",
    },
    "cfo-risk": {
        "title": "Stress-testing liquidity",
        "setup": "A fictional distributor has $40m of cash and a $60m credit line. Its biggest customer is 25% of revenue. Most of its debt is floating-rate.",
        "steps": [
            "Build a 13-week cash forecast as the base case.",
            "Add scenarios people call unlikely: the biggest customer pays 60 days late; interest rates rise 3 points; a key supplier demands cash on delivery.",
            "Run them together as well as separately: what is the lowest cash point, and in which week?",
            "Check the credit line: when is it renewed, what covenants apply, and would the stress case breach them?",
            "Act now while it's cheap: hedge part of the rate exposure, extend the credit line, and reduce dependence on the big customer.",
        ],
        "result": "The board sees not only the expected cash position but how the company survives a bad quarter, and the gaps are closed before they're tested.",
    },
    "cfo-investors": {
        "title": "Guidance after a bad quarter",
        "setup": "A fictional consumer-goods company will miss its quarterly revenue guidance by 6% because of a supply problem now being fixed. The CEO suggests pulling some next-quarter orders forward to soften the miss.",
        "steps": [
            "Refuse the order pull-forward: it borrows from next quarter and is the kind of managed number that destroys trust when found out.",
            "Report the miss plainly, with the cause, its size and what has been done about it.",
            "Give investors evidence the fix is working: supply restored, orders on hand.",
            "Consider moving from quarterly guidance to annual ranges, and explain why.",
            "Check incentives: does any bonus reward hitting the quarter in a way that encourages pull-forwards?",
        ],
        "result": "The share price may dip, but credibility survives. Investors forgive misses they understand; they don't forgive managed numbers.",
    },
    # ------------------------------------------------------------------ COO
    "coo-role": {
        "title": "Writing the CEO-COO split",
        "setup": "A fictional fast-growing company hires its first COO. The CEO founded the company and still approves most decisions.",
        "steps": [
            "Agree what kind of COO this is (Bennett and Miles): here, an executor who runs operations so the CEO can focus on customers, product and investors.",
            "List decisions and assign each: COO owns operations, supply chain, customer service and the operating budget; CEO owns strategy, fundraising, product direction and senior hires.",
            "Mark shared decisions: annual plan, hires reporting to either, anything above $1m.",
            "Agree how disagreements are settled: talk privately first, never in front of the team, CEO decides if stuck.",
            "Tell the organisation who now owns what, and review the split after six months.",
        ],
        "result": "Teams stop going around the COO to the CEO, and the CEO gets time back without losing what matters most.",
    },
    "coo-rhythm": {
        "title": "Designing an operating rhythm",
        "setup": "A fictional chain of 80 clinics has a monthly executive meeting that runs four hours and mostly reviews last month's results.",
        "steps": [
            "Weekly (30 minutes): five leading indicators, such as appointment fill rate, staff vacancies, complaints, waiting times and cancellations. Only exceptions are discussed.",
            "Monthly (90 minutes): results against plan, with each lagging measure paired with a counter-metric (revenue with patient satisfaction).",
            "Quarterly (half a day): priorities and resources; what to start, stop or move.",
            "Same format every time, colour-coded, with red treated as a request for help.",
            "Each week, one leader visits a clinic and reports what they saw.",
        ],
        "result": "Problems show up within a week instead of a month, and the meetings get shorter because they focus on exceptions.",
    },
    "coo-resilience": {
        "title": "Finding the weakest link",
        "setup": "A fictional food distributor depends on one warehouse, one routing software system and one supplier for packaging.",
        "steps": [
            "Map the critical path from order to delivery and mark every single point of failure.",
            "For each, ask what happens if it fails for a week, and what it would cost.",
            "Rank them: the routing system has no backup and only two people know how to run it manually.",
            "Decide what to pay to limit disruption: a second packaging supplier, offline manual routing procedures, cross-training three more people.",
            "Rehearse: run one day a quarter on the backup procedure and fix what breaks.",
        ],
        "result": "Resilience becomes a deliberate, costed choice instead of luck, and the first rehearsal reveals gaps nobody had noticed.",
    },
    # ------------------------------------------------------------------ CHRO
    "chro-partner": {
        "title": "Linking talent to value",
        "setup": "The fictional CHRO of a software company is asked to support a strategy to move from selling licences to subscriptions.",
        "steps": [
            "Identify the roles that create the most value in the new model: customer success managers, pricing analysts and product managers for renewals.",
            "Check who is in them today and how strong they are; you find many customer success roles are filled by former support staff without training.",
            "Plan the gaps: hire senior customer success leaders, train the rest, and move two strong salespeople into renewals.",
            "Change incentives to reward renewals and expansion, not just new licences.",
            "Report to the CEO and CFO in business terms: retention rate and revenue per customer, not training hours.",
        ],
        "result": "HR shows up in the strategy discussion with a talent plan tied to the numbers that decide whether the strategy works.",
    },
    "chro-culture": {
        "title": "Testing an incentive plan before launch",
        "setup": "A fictional telecom company plans to pay retail staff a bonus of $20 for every new phone contract sold.",
        "steps": [
            "Ask: what is the worst behaviour this could reward? Answer: selling contracts customers don't need or don't understand.",
            "Add counter-measures: no bonus on contracts cancelled within 60 days, and a quality score from customer surveys.",
            "Look at who can game it and how; check the plan with front-line staff, who will spot loopholes quickly.",
            "Set up monitoring: complaint rates and cancellations by store and by person.",
            "Agree in advance that if many people game it, you fix the system, not just discipline individuals.",
        ],
        "result": "The plan still rewards sales, but no longer rewards the behaviour that would damage customers and the brand.",
    },
    "chro-succession": {
        "title": "Building a succession slate",
        "setup": "The fictional board of a manufacturer expects its CEO to retire in about four years. There is no written succession plan.",
        "steps": [
            "Define what the next CEO must achieve, based on the strategy, not on the current CEO's profile.",
            "Identify internal candidates and assess them against that profile: one is ready in two years, two are ready in four with development.",
            "Give each a real stretch assignment: running a region, leading an acquisition, presenting to the board.",
            "Map external candidates as a benchmark, without approaching them yet.",
            "Review the slate with the board every year, including candidates' gaps, and keep an emergency successor named at all times.",
        ],
        "result": "When the time comes, the board chooses among tested people instead of rushing a search.",
    },
    # ------------------------------------------------------------------ Technology
    "tech-debt": {
        "title": "Putting technical debt in business terms",
        "setup": "The fictional CTO of an insurer wants $8m over two years to replace a 25-year-old policy system. The board has refused twice when the request was described in technical terms.",
        "steps": [
            "Name the business processes that depend on it: issuing policies, renewals and claims payments.",
            "Quantify the interest being paid: new products take nine months to launch instead of two; outages cost about $1.5m last year.",
            "Estimate the risk: the system runs on hardware no longer supported, and only three staff know the code.",
            "Offer staged options: stabilise for $1m, replace in phases for $8m, or full replacement at once for $12m.",
            "Recommend the phased plan with milestones, and ask for a standing share of engineering capacity for debt reduction.",
        ],
        "result": "The board approves because it sees cost, risk and choices in its own language.",
    },
    "tech-cyber": {
        "title": "Running a ransomware tabletop exercise",
        "setup": "The fictional executive team of a regional hospital group runs a two-hour exercise: at 6 a.m. on a Monday, ransomware locks the patient record system.",
        "steps": [
            "Hour one, minute by minute: who is called first, who can decide to disconnect systems, how clinicians keep treating patients without records.",
            "Test backups on paper: are offline backups recent, and how long would restoring take?",
            "Test escalation: when does the board hear? When is it reportable to regulators, and who decides?",
            "Test communications: what do staff, patients and the media hear, and when?",
            "Write down every gap found (here, no one was sure who could authorise shutting down the network) and assign owners and dates.",
        ],
        "result": "The team finds its gaps in a meeting room instead of during a real attack.",
    },
    "tech-change": {
        "title": "Turning a one-way door into a two-way door",
        "setup": "A fictional payments company plans to update the software on all 200,000 of its card terminals at once on Saturday night.",
        "steps": [
            "Ask: if this update fails, can we undo it quickly for everyone? No: terminals would need site visits. That makes it a one-way door.",
            "Stage it: 1% of terminals first, then 10%, then everyone, with a pause at each stage.",
            "Define stop signals tied to customer impact: failed transactions or crash rates above normal stop the rollout automatically.",
            "Add a rollback path: keep the previous version on the terminal so it can revert remotely.",
            "Prepare communications in advance for merchants in case the first stage fails.",
        ],
        "result": "A failure now affects 2,000 terminals for an hour instead of 200,000 for days.",
    },
    # ------------------------------------------------------------------ CMO
    "cmo-mandate": {
        "title": "Agreeing the CMO mandate before day one",
        "setup": "A fictional consumer-goods CEO wants a new CMO to 'drive growth'. The candidate notices that pricing sits with sales and product decisions with R&D.",
        "steps": [
            "Ask the CEO what growth means: revenue, market share or new customers, and over what period.",
            "List the levers that drive it, and who controls each today: brand, pricing, product, channels, customer experience.",
            "Agree which levers the CMO will own or co-own; here, brand and customer experience, plus a formal say on pricing.",
            "Agree the measures and timescale: market share and brand preference over two years, new-customer growth each quarter.",
            "Write it down and share it with the executive team before the start date.",
        ],
        "result": "The CMO starts with authority that matches the expectations, removing the most common cause of early exits.",
    },
    "cmo-brand": {
        "title": "Checking a campaign against behaviour",
        "setup": "A fictional airline's agency proposes a campaign: 'We put you first.' The airline ranks near the bottom on punctuality and complaint handling.",
        "steps": [
            "List the promises the campaign makes.",
            "Check each against what customers actually experience: data on delays, complaints and refund times.",
            "Find the gaps: refunds take six weeks; delays are communicated late.",
            "Fix the behaviour first, or pick a promise you already keep (for example, 'the most legroom in economy', if true).",
            "Launch only when proof points exist, and use them in the campaign.",
        ],
        "result": "The airline avoids a campaign that would have turned its weaknesses into the story.",
    },
    "cmo-pricing": {
        "title": "Planning a price increase",
        "setup": "A fictional software company needs to raise its main plan from $40 to $48 a month because its costs have risen.",
        "steps": [
            "Explain it in customer terms: the features added in the last two years and what's coming next.",
            "Give notice: announce three months ahead, and never on the same day as another change.",
            "Offer options: existing customers keep the old price for six months; a smaller plan at $35 for those who need less.",
            "Brief support and sales teams first, with answers to the likely questions.",
            "Watch churn, downgrades and complaints weekly after the change, and be ready to adjust.",
        ],
        "result": "Customers understand why, have choices, and hear it in time. Revenue rises without a wave of cancellations.",
    },
    # ------------------------------------------------------------------ Board Mandates
    "bmd-ma-deal": {
        "title": "Setting a walk-away price",
        "setup": "A fictional chemicals group is bidding for a rival valued at $1.0bn on the stock market. Management estimates cost synergies of $60m a year and revenue synergies of $40m a year.",
        "steps": [
            "Value the cost synergies after the cost of achieving them: $60m a year, capitalised at about 8 times, less $100m of integration costs, is about $380m.",
            "Discount the revenue synergies heavily: most deals miss them. Count half, about $160m, and treat it as upside, not as part of the price.",
            "Set the walk-away price before the auction: $1.0bn plus most of the cost synergies, about $1.3bn, a 30% premium.",
            "Write the deal thesis in one paragraph: why we are the best owner and what must go right.",
            "Agree as a board that a bid above $1.3bn needs a new thesis, not just a bigger number.",
        ],
        "result": "When a rival bidder pushes the price to $1.4bn, the board walks away, avoiding the winner's curse.",
    },
    "bmd-ma-integrate": {
        "title": "A 100-day integration plan",
        "setup": "A fictional software company closes the acquisition of a smaller rival with 300 staff. Its thesis depends on keeping the rival's engineering team and cross-selling to its customers.",
        "steps": [
            "Before closing, name an integration leader from each side and decide what integrates fast (finance, legal) and what stays separate for now (engineering, product).",
            "Day one: retention conversations with the 30 key engineers, with clear roles and retention terms.",
            "First 30 days: tell all customers what changes (nothing they don't want) and who their contact is.",
            "Within 100 days: put the synergy plan in the budget, with an owner for each item, tracked monthly.",
            "Run a culture check: how decisions are made in each company, and agree how they'll be made now.",
        ],
        "result": "The people the deal paid for stay, customers don't leave, and the synergies are tracked like any other budget line.",
    },
    "bmd-activism": {
        "title": "Thinking like an activist first",
        "setup": "The fictional board of a consumer-goods company holds its annual review. Shares have lagged peers for three years.",
        "steps": [
            "Ask an adviser to write the activist's letter: where we underperform peers, which units are worth more to someone else, where capital is wasted.",
            "Read it honestly as a board: which points are right?",
            "Act on the valid ones now: sell a non-core unit, tighten capital spending, add a director with industry experience.",
            "Explain the plan to the largest shareholders in year-round meetings, not only when attacked.",
            "Prepare the response team (lawyers, bankers, communications) so it's ready if a stake appears.",
        ],
        "result": "If an activist arrives, much of its case has already been addressed, and shareholders have heard the board's plan first.",
    },
    "bmd-ai-board": {
        "title": "Building an AI inventory with risk tiers",
        "setup": "A fictional bank's board asks management for a view of where AI is used. Nobody has a full list.",
        "steps": [
            "Ask every department and the procurement team to list AI tools built, bought or used, including features inside existing software.",
            "For each, record the owner, the purpose, the data used and who is affected.",
            "Assign risk tiers: a credit-scoring model is high-risk under the EU AI Act; a marketing-copy assistant is low; anything near a banned use is stopped.",
            "Set controls by tier: high-risk tools get bias testing, documentation and human review; low-risk tools get a basic policy.",
            "Report the inventory to the board committee, and refresh it at least yearly.",
        ],
        "result": "The board can now see where AI is used and focus its oversight on the few high-risk uses.",
    },
    "bmd-ai-run": {
        "title": "A launch checklist for a customer chatbot",
        "setup": "A fictional telecom company plans to launch a chatbot that answers billing questions and can apply credits up to $50.",
        "steps": [
            "Contract: no training on our data, data location, liability for wrong outputs, incident reporting and exit terms.",
            "Red-team it with 200 real and tricky questions, especially refunds and edge cases; narrow its job where it fails.",
            "Ground answers in the actual policy pages, log every conversation, and give customers a one-click route to a person.",
            "Agree who can switch it off and how wrong answers will be corrected; assume you'll be held to what it says.",
            "Launch to 5% of customers first, comparing resolution, complaints and credit errors with human agents.",
        ],
        "result": "The bot goes live safely, with evidence of its quality before it reaches every customer.",
    },
    # ------------------------------------------------------------------ Hiring Judgment
    "hir-method": {
        "title": "Turning a 'great feeling' into evidence",
        "setup": "A fictional CEO is hiring a CFO. After unstructured interviews, the panel loves one candidate ('a natural leader') and is lukewarm on another.",
        "steps": [
            "Write the scorecard first: mission, five outcomes for the first two years, and competencies.",
            "Ask both finalists the same structured questions, each tied to an outcome, and score answers against a written rubric.",
            "Add a work sample: analyse the company's last two years of accounts and present three priorities.",
            "Each interviewer scores independently before the debrief; the most senior person speaks last.",
            "Run deep reference calls focused on the scorecard outcomes.",
        ],
        "result": "The scores favour the second candidate on four of five outcomes, and the panel can explain why.",
    },
    "hir-product": {
        "title": "A product leader work sample",
        "setup": "A fictional company is hiring a VP of Product. It wants someone who decides what to build, not just a delivery manager.",
        "steps": [
            "Build the sample from your own product: anonymised usage data showing that new users drop off in week two.",
            "Ask for a short discovery plan: what they'd want to learn, how, and how they'd judge value, usability, feasibility and viability.",
            "In the interview, ask about outcomes they changed (retention, conversion), not features shipped.",
            "Score with a rubric agreed in advance: problem framing, use of evidence, testing ideas cheaply, commercial sense.",
            "Check references on outcomes, not output.",
        ],
        "result": "Candidates who talk only about roadmaps and releases stand out clearly from those who start with the customer problem.",
    },
    "hir-marketing": {
        "title": "Defining the CMO role before the search",
        "setup": "A fictional retailer's CEO wants 'a CMO who drives sales'. The draft job description lists brand, social media and events.",
        "steps": [
            "Decide which kind of role it is: strategist, commercializer or enterprise-wide P&L leader. The CEO wants revenue growth, so commercializer or P&L leader.",
            "Fix the mismatch: give the role pricing input and ownership of customer acquisition, not just communications.",
            "Write measurable outcomes: new-customer growth, repeat purchase rate, brand preference.",
            "In interviews, test the balance between brand building and sales activation, and how candidates proved what caused results.",
            "Use a work sample: a 12-month growth plan for one of your product lines with the budget split explained.",
        ],
        "result": "The role is set up to succeed before anyone is hired, and candidates are tested on what the job actually needs.",
    },
    "hir-operations": {
        "title": "Choosing the right kind of COO",
        "setup": "A fictional founder-CEO with a strong product and sales background wants to hire a COO.",
        "steps": [
            "Start with the CEO's gaps: operations, finance processes and scaling the team.",
            "Pick the type: an executor or 'other half' who runs daily operations, not a change agent.",
            "Write the scorecard: on-time delivery from 85% to 97%, a monthly operating review in place, two key leadership hires made.",
            "Test with a case: diagnose a real operational bottleneck from your data and outline a 90-day plan.",
            "Take references from people who reported to each candidate, not only their bosses.",
        ],
        "result": "The company hires for the role its CEO actually needs, and sees how each candidate leads people, not just their results.",
    },
    "hir-project": {
        "title": "Testing a program director with base rates",
        "setup": "A fictional utility is hiring a program director for a $200m system replacement. One candidate has three certifications and no comparable program; another has delivered two similar programs, one late.",
        "steps": [
            "Ask each candidate to estimate the timeline and cost of your program, and how they got the numbers.",
            "Look for the outside view: do they start from how similar programs actually performed?",
            "Ask for a time they raised bad news early, and what happened.",
            "Weigh the delivery record of similar work above certificates; ask the second candidate what they learned from the late program.",
            "Check references with sponsors of their past programs.",
        ],
        "result": "The experienced candidate gives a more realistic plan and explains the late program honestly; the panel picks proven delivery over credentials.",
    },
}
