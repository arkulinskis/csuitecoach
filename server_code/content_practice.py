"""Extra drill items (added 2026-11-28) for the modules that had 5-7 cards and 3 advice calls.

Curriculum._add_track appends these AFTER a module's own cards and advice, so existing item ids (module:c1.., :a1..)
and members' progress stay the same. Every fact comes from the module's own briefing or cases.
Format per module: {"cards": [(question, answer, note)], "advice": [(text, sound, why)]}.
"""

EXTRA = {
    "core-decide": {
        "cards": [("How did one CEO in the CEO Genome research describe when he made a call?", "Once he had about 65% certainty.", "HBR, 2017.")],
        "advice": [("Send every reversible decision to the executive committee so nothing slips through.", False, "Treating two-way doors like one-way doors is how big organisations get slow.")],
    },
    "core-direction": {
        "cards": [("What did Kodak do with the digital camera it invented in 1975?", "Shelved it, because it threatened the film business.", "")],
        "advice": [("Give every unit the same budget increase to keep things fair.", False, "Spreading resources thinly is the opposite of the bold, early moves the best CEOs make.")],
    },
    "core-leaders": {
        "cards": [("How many teams did Google's Project Aristotle study?", "180.", "It found psychological safety the most important of five dynamics.")],
        "advice": [("When someone brings you bad news, thank them before asking what went wrong.", True, "How you react to the first red decides whether you ever see the next one.")],
    },
    "core-board": {
        "cards": [("What did NACD's 2025 Blue Ribbon Commission put at the centre of the board-CEO relationship?", "Trust, supported by clear roles and routine executive sessions.", "")],
        "advice": [("Ask for regular executive sessions only when there is a problem with the CEO.", False, "NACD recommends them as routine, so they aren't read as a sign of trouble.")],
    },
    "core-stakeholders": {
        "cards": [("What is the rule underneath Indra Nooyi's letters to executives' parents?", "Specific, personal and true beats polished and generic.", "")],
        "advice": [("Bundle the price rise and the service split into one message to get the bad news over with.", False, "Netflix did exactly that in 2011; the apology disappeared and subscribers left.")],
    },
    "core-crisis": {
        "cards": [("About how many Windows machines did the July 2024 CrowdStrike update crash?", "About 8.5 million.", "")],
        "advice": [("Stay silent until you have all the facts, so you don't have to correct yourself.", False, "Say what you know and don't know, what you're doing and when you'll update; silence fills with speculation.")],
    },
    "ceo-first100": {
        "cards": [("What do Spencer Stuart's CEOs say causes many new-CEO failures?", "Not building a strong top team quickly enough.", "")],
        "advice": [("Bring a ready-made 100-day plan from your last company and start on day one.", False, "BCG and Watkins both warn: diagnose this company's situation first.")],
    },
    "ceo-capital": {
        "cards": [("What did reporting note about Boeing's buyback timing in 2018-2019?", "Its board approved a $20 billion buyback less than two months after the first 737 MAX crash.", "")],
        "advice": [("Move capital between units each year based on opportunity, not last year's budget.", True, "McKinsey finds companies that reallocate actively tend to outperform.")],
    },
    "ceo-transform": {
        "cards": [("About how many US Starbucks stores closed for retraining on 26 February 2008?", "About 7,100, for roughly three hours.", "")],
        "advice": [("In a fight for survival, keep running every experiment you started in good times.", False, "Horowitz: a wartime CEO focuses everything on the one fight that matters.")],
    },
    "cfo-faces": {
        "cards": [("Which two of the four faces do most new CFOs start in?", "Steward and operator, the roles they were trained for.", "Deloitte.")],
        "advice": [("A CFO should ask 'what has to be true for this to work?' before saying no.", True, "That is the catalyst role: better decisions, not just control.")],
    },
    "cfo-risk": {
        "cards": [("What accounting label kept SVB's bond losses out of reported earnings?", "'Held to maturity'.", "The losses were still real when it needed cash.")],
        "advice": [("Stress-test only the scenarios the team thinks are likely.", False, "SVB's lesson: test the scenario everyone calls unlikely, such as rates rising fast.")],
    },
    "cfo-investors": {
        "cards": [("About how many unauthorised accounts did Wells Fargo employees open?", "About two million.", "")],
        "advice": [("Warn investors early about a miss you can see coming.", True, "Investors forgive misses they were warned about; they don't forgive surprises.")],
    },
    "coo-role": {
        "cards": [("What is an 'heir apparent' COO?", "A COO groomed to become the next CEO, as Mark Fields was at Ford.", "Bennett and Miles, 2006.")],
        "advice": [("Leave the CEO-COO split unwritten so it can flex.", False, "Unclear splits are the most common cause of COO failure; write down who owns what.")],
    },
    "coo-rhythm": {
        "cards": [("What made Mulally's Thursday review work?", "Rhythm and safety: the same format every week and an expectation of honesty, so problems surfaced early.", "")],
        "advice": [("Spend regular time where the work happens, not just in reviews.", True, "Going to see the plant, call centre or warehouse shows what dashboards miss.")],
    },
    "coo-resilience": {
        "cards": [("Who had warned for years that Southwest's crew-scheduling system was outdated?", "Pilots' representatives (and unions).", "")],
        "advice": [("Resilience pays for itself, so it doesn't need a decision.", False, "It costs money in good years; leadership must decide how much disruption to tolerate and what to pay to limit it.")],
    },
    "chro-partner": {
        "cards": [("What did Charan propose doing with HR's administrative work in 2014?", "Putting it under the CFO, with a separate leadership-and-organisation function.", "'It's Time to Split HR'.")],
        "advice": [("A CHRO earns the strategic seat by talking about training hours and engagement scores.", False, "CHROs earn it by understanding the business model and linking talent to value.")],
    },
    "chro-culture": {
        "cards": [("When many people break a rule in the same way, where is the problem?", "In the system: incentives, targets and what is tolerated.", "")],
        "advice": [("Fire the people who broke the rules and keep the sales targets unchanged.", False, "Wells Fargo did that for years; it only hid the problem.")],
    },
    "chro-succession": {
        "cards": [("What did Disney create after its 2020 succession failed?", "A dedicated succession committee of the board.", "")],
        "advice": [("Show the board only the strongest internal candidates, to keep confidence high.", False, "The CHRO owes the board an honest view of the bench, including gaps.")],
    },
    "tech-debt": {
        "cards": [("What 'interest' does technical debt charge?", "Slower changes and more incidents, and under stress it can be called in all at once.", "")],
        "advice": [("Explain the legacy-system risk to the board in terms of failure cost and business processes.", True, "Boards rarely act on technical language; translate it into cost, likelihood and staged fixes.")],
    },
    "tech-cyber": {
        "cards": [("How did Maersk's chairman later describe its security before NotPetya?", "'Basically average'.", "")],
        "advice": [("Keep offline backups and rehearse restoring from them.", True, "Maersk's recovery depended on one offline server by luck; resilience shouldn't.")],
    },
    "tech-change": {
        "cards": [("What did CrowdStrike commit to after the July 2024 outage?", "Staged deployment of such content updates.", "")],
        "advice": [("A small configuration change can go to all customers at once.", False, "If everyone gets it at once and it can't be rolled back quickly, it's a one-way door however small it looks.")],
    },
    "cmo-mandate": {
        "cards": [("In which kind of companies was CMO tenure shortest in Spencer Stuart's 2025 study?", "Consumer companies.", "")],
        "advice": [("Agree what marketing owns and how it will be measured before the CMO starts.", True, "Mismatched expectations are the most common cause of CMO exits.")],
    },
    "cmo-brand": {
        "cards": [("How quickly did Tylenol regain much of its market share after 1982?", "Within about a year.", "With tamper-resistant packaging that became the industry standard.")],
        "advice": [("A strong campaign can make up for a product experience that contradicts it.", False, "When what a company says and does diverge, the gap becomes the story.")],
    },
    "cmo-pricing": {
        "cards": [("What did Netflix do with Qwikster weeks after announcing it?", "Reversed the split.", "It still lost about 800,000 US subscribers that quarter.")],
        "advice": [("Offer loyal customers a period at the old price when you raise prices.", True, "Options and notice protect trust during a price change.")],
    },
}
