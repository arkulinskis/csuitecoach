"""The Boardroom (2026-12-26): decisions over five rounds, where earlier answers come back. Content only; the rules are in
Boardroom.py.

Every company and person here is INVENTED (the page says so on every scenario). Facts about real companies, laws and
studies appear only in a round's "fact", each from a page opened and read on 26 December 2026 (its own date is in the text).

Scenario: id, title, company, role, you (one line), photo, minutes, free, decision (what the board votes on at the end),
seats (six: id, name, title, cares, start), rounds (five), endings (carried / narrow / deferred / lost).
Round: id, when, title, text [paragraphs], ask, back [(move id, did, text, {seat: change})], moves, model, study (module id), fact.
    back: shown at the start of the round. did=True when the member DID that earlier move, False when they did not.
Move: (id, text, good, {seat: change}, why). Good moves and traps are shown mixed and unmarked until the member has rated
their own written answer. Move ids are stored with members' answers: never rename or remove one.
"""

FACT_MA = ("Shareholders of acquiring firms lost 12 cents around the announcement for every dollar spent on acquisitions from 1998 "
           "to 2001. A small number of very large losses drove the total.",
           "Moeller, Schlingemann and Stulz, Journal of Finance, 2005",
           "https://econpapers.repec.org/RePEc:bla:jfinan:v:60:y:2005:i:2:p:757-782")
FACT_PROCESS = ("A study of 1,048 business decisions over five years found that the quality of the process mattered more than the "
                "quality of the analysis, by a factor of six.",
                "Lovallo and Sibony, reported in Decisive (Heath and Heath), Stanford Social Innovation Review excerpt",
                "https://ssir.org/books/excerpts/entry/decisive")
FACT_FD = ("Under the US rule on fair disclosure, a listed company that lets material news slip by accident must make it public "
           "promptly: at the latest within 24 hours, or before the next day's trading in New York starts if that is later.",
           "17 CFR 243.101, Regulation FD (Cornell Legal Information Institute)",
           "https://www.law.cornell.edu/cfr/text/17/243.101")
FACT_PREMORTEM = ("In a premortem the team is told the plan has already failed and writes down why. Klein cites a 1989 study in which "
                  "imagining that an event had already happened helped people find 30% more of the reasons.",
                  "Gary Klein, Performing a Project Premortem, Harvard Business Review, September 2007",
                  "https://hbr.org/2007/09/performing-a-project-premortem")
FACT_CISA = ("The official US checklist starts with finding out which systems are hit and isolating them at once, and tells teams to "
             "use phone calls or other separate channels, because the attackers may be reading your messages.",
             "CISA, StopRansomware: I've been hit by ransomware (read December 2026)",
             "https://www.cisa.gov/stopransomware/ive-been-hit-ransomware")
FACT_SEC = ("SEC staff guidance of 24 June 2024: paying a ransom does not remove the duty to judge whether the incident is material, "
            "and a material one must be reported within four business days of that judgement, even when the attack is over.",
            "Morrison Foerster on the SEC staff's guidance, June 2024",
            "https://www.mofo.com/resources/insights/240625-u-s-sec-issues-updated-guidance-on-cybersecurity-disclosure")
FACT_HYDRO = ("Norsk Hydro was hit in March 2019. All 35,000 employees were affected. It refused to pay, restored from backups, and "
              "held daily webcasts and press conferences. The cost approached 71 million dollars.",
              "Microsoft, Hackers hit Norsk Hydro with ransomware, December 2019",
              "https://news.microsoft.com/source/features/digital-transformation/hackers-hit-norsk-hydro-ransomware-company-responded-transparency/")
FACT_CERC = ("The CDC teaches crisis teams to be first, be right and be credible: say what is known, what is not known and what is "
             "being done to find out, and promise nothing that is not yet certain.",
             "CDC, Crisis and Emergency Risk Communication (CERC)",
             "https://stacks.cdc.gov/view/cdc/129471/cdc_129471_DS1.pdf")
FACT_RECESSION = ("Of 4,700 public companies followed through three downturns, 17% went out of business and 9% came out stronger than "
                  "before. The strong ones cut costs and kept investing: Target raised capital spending by 50%.",
                  "Fortune on Ranjay Gulati's research, 16 December 2026",
                  "https://fortune.com/2026/12/16/recession-companies-boldness-uncertainty-harvard-gulati/")
FACT_EU = ("In the EU, the duties for high-risk uses such as hiring now start on 2 December 2027 instead of 2 August 2026. A tool "
           "already on the market is covered only if it is substantially changed after that date.",
           "Orrick, EU AI Act Update, July 2026",
           "https://www.orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes")
FACT_NYC = ("New York City requires a yearly independent bias audit of automated hiring tools, a public summary and notice to "
            "candidates. A state audit in December 2025 called the city's enforcement ineffective, so closer checks may follow.",
            "DLA Piper, 30 January 2026",
            "https://www.dlapiper.com/en/insights/publications/2026/01/critical-audit-of-nyc-ai-hiring-law-signals-increased-risk-for-employers")
FACT_CO = ("Colorado's new law is due on 1 January 2027, unless a court challenge delays it: notice before an automated tool is used, an "
           "explanation within 30 days of a refusal, and a human review by someone allowed to change the decision.",
           "Davis Wright Tremaine, May 2026",
           "https://www.dwt.com/blogs/privacy--security-law-blog/2026/05/colorado-ai-act-repeal-new-transparency-law")

SCENARIOS: list = [
    # ------------------------------------------------------------------------------------------------- 1
    {
        "id": "vote", "title": "The Acquisition Vote", "company": "Halden Marine", "role": "Chief Executive", "photo": "ph-board-table",
        "minutes": 25, "free": True, "skill": "board",
        "you": "You want to buy Northlight Sensors for 420 million dollars. The board votes in three weeks.",
        "decision": "Buy Northlight Sensors on the terms you recommend",
        "seats": [
            {"id": "chair", "name": "Ingrid Solheim", "title": "Chair", "cares": "No surprises, and a board that decides rather than applauds", "start": 0},
            {"id": "audit", "name": "Marcus Bell", "title": "Audit committee chair", "cares": "What could go wrong, in numbers", "start": -1},
            {"id": "founder", "name": "Teodor Halden", "title": "Founder's son, owns 12%", "cares": "The company his father built", "start": -1},
            {"id": "cfo", "name": "Priya Raman", "title": "Finance director", "cares": "A price she can defend", "start": 0},
            {"id": "customer", "name": "Helen Osei", "title": "Independent, former shipowner", "cares": "What customers would notice", "start": 0},
            {"id": "investor", "name": "Victor Lang", "title": "Investor director", "cares": "Better uses for the same money", "start": -1},
        ],
        "rounds": [
            {"id": "r1", "when": "Three weeks before the vote", "title": "Who hears it first?",
             "text": ["You have signed a non-binding letter of intent. Your team loves the deal: Northlight makes the sensors that every new ship "
                      "will need, and the model shows 38 million a year in savings and extra sales.",
                      "Only Priya knows the price. The board pack goes out in two weeks. Marcus has said twice this year that the company "
                      "buys too easily."],
             "ask": "Who do you talk to before the paper goes out, in what order, and what do you settle for yourself first?",
             "back": [],
             "moves": [
                 ("v-chair", "Called the chair first and agreed how the board would work through it", True, {"chair": 1, "customer": 1}, "Ingrid can only run a real debate if she has time to prepare one."),
                 ("v-sceptic", "Met the most doubtful directors one by one and asked what would change their mind", True, {"audit": 1, "investor": 1}, "A doubt heard early is a question. The same doubt heard at the meeting is a vote."),
                 ("v-perfect", "Kept the board out of it until the paper was complete", False, {"chair": -2, "audit": -1}, "To a board, a finished paper with no warning looks like a decision already taken."),
                 ("v-walk", "Fixed the highest price you would pay before going further", True, {"cfo": 1, "audit": 1}, "A limit set before the excitement is the only one that holds."),
                 ("v-done", "Told a few directors privately that the deal was as good as done", False, {"founder": -1, "investor": -1}, "Directors compare notes. Being managed costs you more than being asked."),
                 ("v-why", "Explained what customers would get from it, not only the numbers", True, {"customer": 1, "founder": 1}, "Helen and Teodor judge a deal by the ship, not by the spreadsheet."),
             ],
             "model": "I call Ingrid today, before anyone else, and tell her the price, my reasons and what I am unsure about. We agree that the board gets "
                      "two conversations: one to question, one to decide. Then I see Marcus and Victor alone and ask one thing: what would you need to "
                      "see to support this, and what would make you vote no? I see Teodor in the workshop, not in my office, because for him this is "
                      "about the company's name. Before any of it, Priya and I write down the highest price we will pay, and I give her the right to stop me.",
             "study": "core-board", "fact": FACT_MA},
            {"id": "r2", "when": "Ten days before the vote", "title": "The 41% customer",
             "text": ["Your advisers call. One customer brings in 41% of Northlight's sales, and that contract ends in fourteen months. The seller never "
                      "mentioned it. Your bankers say it is normal in this industry.",
                      "The seller wants your signature by Friday, or they will talk to someone else."],
             "ask": "What do you do about the customer, the price, the Friday deadline and your board?",
             "back": [
                 ("v-chair", False, "Ingrid heard about the letter of intent from Teodor. She rings you: \"I should never be the second to know.\"", {"chair": -1}),
                 ("v-sceptic", True, "Because you asked Marcus what worried him, he had already sent you three questions. One of them was about large customers.", {"audit": 1}),
                 ("v-done", True, "Victor and Teodor have compared notes. Both were told the deal was done. Neither had agreed to it.", {"investor": -1, "founder": -1}),
             ],
             "moves": [
                 ("v-tell", "Told the chair and the audit chair the same day, with what you did not know yet", True, {"chair": 1, "audit": 1}, "Bad news keeps its value for about a day. After that the question is why you waited."),
                 ("v-friday", "Agreed to Friday to keep the deal alive", False, {"cfo": -1, "investor": -1}, "The deadline is the seller's tool. It tells you what they fear you will find."),
                 ("v-reprice", "Changed the terms: a lower price, or part of it paid only if the customer renews", True, {"cfo": 1, "investor": 1}, "If the risk is real, the seller should carry some of it."),
                 ("v-appendix", "Put it in an appendix and planned to mention it if someone asked", False, {"audit": -2, "chair": -1}, "Marcus reads appendices. So will a judge, if it ever comes to that."),
                 ("v-call", "Asked to speak to that customer before signing anything", True, {"customer": 1, "audit": 1}, "One hour with the customer is worth more than the model built around them."),
                 ("v-refuse", "Refused the Friday deadline and gave your own date", True, {"founder": 1, "chair": 1}, "Teodor's father walked away from two deals. He tells that story often."),
             ],
             "model": "I ring Ingrid and Marcus this afternoon: what we found, what we don't know, and when I will know more. I tell the seller that Friday is "
                      "not possible, that I need an hour with the customer, and that I will answer by the 14th. If the customer won't talk about "
                      "renewal, a third of the price is paid only when they sign again. And I tell my own team that walking away is a real outcome, "
                      "because they have stopped believing it is.",
             "study": "bmd-ma-deal", "fact": None},
            {"id": "r3", "when": "Six days before the vote, 7.10 in the morning", "title": "It is in the paper",
             "text": ["A business site has the story, with the price. Your shares are listed; they open in two hours. Staff at both companies are reading it "
                      "on the way to work, and your largest shareholder has just left you a message.",
                      "The reporter would like a comment by eight."],
             "ask": "What happens in the next two hours, and who speaks to whom?",
             "back": [
                 ("v-tell", False, "Marcus reads about the 41% customer in the same article. He sends a one-line message: \"When did you know?\"", {"audit": -2, "chair": -1}),
                 ("v-refuse", True, "Because you had already refused the Friday deadline, there is nothing signed to defend. You have room to think.", {"cfo": 1}),
                 ("v-friday", True, "You had promised the seller an answer by Friday. The site knows that too, and calls it a rush.", {"investor": -1}),
             ],
             "moves": [
                 ("v-hour", "Got the chair, the finance director and the lawyers on one call within the hour", True, {"chair": 1, "cfo": 1}, "The first hour decides how many versions of the story there will be."),
                 ("v-shareholder", "Rang the largest shareholder to calm them before anything was public", False, {"audit": -2, "investor": -1}, "A private word about something this big can break the disclosure rules, whatever you meant by it."),
                 ("v-same", "Published one short statement, the same words for everyone at the same time", True, {"investor": 1, "audit": 1}, "Equal news for all is the rule, and it is also the calmest thing you can do."),
                 ("v-deny", "Told the reporter the story was wrong", False, {"chair": -2, "investor": -1}, "You will need to be believed next week."),
                 ("v-staff", "Spoke to your own people the same morning, including what you could not say", True, {"founder": 1, "customer": 1}, "People forgive \"I can't tell you yet\". They remember reading it on the train."),
                 ("v-noblame", "Looked for the leak later and quietly, without accusing directors", True, {"chair": 1}, "A hunt for the leaker now costs you the votes you need on Thursday."),
             ],
             "model": "7.20: Ingrid, Priya and our lawyers on one call. By 8.30 we publish three sentences: we are in talks, nothing is signed, we will say more "
                      "when there is something to say. Nobody rings a shareholder before that is out. At nine I stand in the canteen and say the same three "
                      "sentences, and then what I can't answer and when I will. The reporter gets the statement and no colour. I will look for the leak "
                      "after the vote.",
             "study": "exe-crisiscomms", "fact": FACT_FD},
            {"id": "r4", "when": "Three days before the vote", "title": "Two pages",
             "text": ["Ingrid wants the paper tonight. \"Two pages,\" she says. \"If you can't get it on two pages, you haven't decided what you think.\"",
                      "Your team has sent you eighty-four slides."],
             "ask": "Write the heart of the paper: what you recommend, on what terms, and what a careful director needs to see.",
             "back": [
                 ("v-walk", False, "Priya asks the question you never settled: \"What is the number where we stop?\" You have no answer that isn't new.", {"cfo": -1, "audit": -1}),
                 ("v-call", True, "The customer talked to you. They will renew, if Northlight's engineers stay for two years. That is now a condition you can write down.", {"customer": 1, "investor": 1}),
                 ("v-staff", False, "Helen has had calls from two shipowners. Your own service engineers told them the company is being sold.", {"customer": -1, "founder": -1}),
             ],
             "moves": [
                 ("v-first", "Put your recommendation, the price and the terms in the first lines", True, {"chair": 1, "investor": 1}, "Directors read the rest differently once they know what is being asked."),
                 ("v-against", "Gave the best case against the deal its full strength", True, {"audit": 1, "investor": 1}, "If you don't write it, someone will say it, and better."),
                 ("v-slides", "Sent the full slide deck so that nothing was missing", False, {"chair": -1, "customer": -1}, "Eighty-four slides move the work of deciding from you to them."),
                 ("v-options", "Compared it with other uses of the money, including doing nothing", True, {"investor": 1, "founder": 1}, "Victor's real question is never \"is this good?\" It is \"is this the best?\""),
                 ("v-best", "Showed the best-case figures and left the worst case for questions", False, {"audit": -2, "cfo": -1}, "Priya has to sit next to that number."),
                 ("v-believe", "Listed what must be true for it to work, each with a number", True, {"cfo": 1, "audit": 1}, "Now the board can check three beliefs instead of trusting one total."),
             ],
             "model": "\"I recommend that we buy Northlight for up to 390 million, a third of it paid only when their largest customer renews. It works if three "
                      "things are true: the customer renews, eight named engineers stay two years, and we save at least 20 million a year, not the 38 in the "
                      "model. The best argument against: we have never run a software business, and the same money would replace both presses in the yard. "
                      "If two of the three are not true by the end of the first year, we stop investing and sell. Doing nothing costs us a place on new "
                      "ships from about 2030.\"",
             "study": "exe-boardpaper", "fact": FACT_PROCESS},
            {"id": "r5", "when": "The vote", "title": "\"Why is this different?\"",
             "text": ["The room is quiet. Teodor puts down his pen. \"In 1994 we bought a sensor firm. It nearly sank us, and it broke my father's heart. Everyone "
                      "at this table was sure then, too. Why is this different?\"",
                      "Helen has not said a word for twenty minutes."],
             "ask": "Answer Teodor, and then say exactly what you are asking the board to decide.",
             "back": [
                 ("v-against", False, "Marcus has written the case against the deal himself, and hands out copies. It is good. You are now answering his paper instead of yours.", {"audit": -1, "chair": -1}),
                 ("v-options", True, "Victor starts by saying that he checked your comparison with the presses and found it fair.", {"investor": 1}),
                 ("v-shareholder", True, "Ingrid opens with a warning from the lawyers about the call you made to the shareholder. It takes fifteen minutes, and it takes the air out of the room.", {"chair": -1, "audit": -1}),
             ],
             "moves": [
                 ("v-same94", "Said plainly what is the same as in 1994 before saying what is different", True, {"founder": 2, "chair": 1}, "He asked whether you know the risk. Start with the part he is right about."),
                 ("v-stop", "Named the point at which you would stop, and who would call it", True, {"audit": 1, "investor": 1}, "A yes with a way out is an easier yes."),
                 ("v-push", "Pressed for a unanimous vote to show confidence", False, {"chair": -1, "founder": -1}, "A forced yes comes back as an \"I always had doubts\"."),
                 ("v-owner", "Named the person who will run the integration, and their first hundred days", True, {"cfo": 1, "customer": 1}, "Deals are bought by chief executives and lost by nobody in particular."),
                 ("v-silent", "Asked Helen what she was thinking", True, {"customer": 2, "chair": 1}, "Silence in a boardroom is information."),
                 ("v-blame", "Said the old management had simply done it badly", False, {"founder": -2}, "That was his father."),
             ],
             "model": "\"Teodor, the same thing could happen again. We would again be buying something we don't fully understand, from people who may leave. What is "
                      "different is what we do about it. Eight engineers sign before we do. A third of the price waits for the customer. And Priya, not I, "
                      "decides at month twelve whether we go on. Helen, you know these customers better than any of us: what am I missing? ... Then this is what "
                      "I ask you to decide today: buy Northlight, up to 390 million, on those three conditions. If you want a week more, I would rather have a "
                      "week than a vote you don't mean.\"",
             "study": "bmd-ma-integrate", "fact": FACT_PREMORTEM},
        ],
        "endings": {
            "carried": ("The board says yes, and means it", "They back the deal with your conditions written into the minutes. Afterwards Ingrid says the meeting was easy because the work was done before it."),
            "narrow": ("The board says yes, with a long list", "You have your deal and a review every quarter. The directors who voted against you will remember who was surprised, and when."),
            "deferred": ("Not today", "The board wants another month. The seller may not wait. Nobody said the deal was bad; they said they were not ready, and that part was yours."),
            "lost": ("The board says no", "Ingrid closes the folder. \"It may have been a good deal,\" she says on the way out. \"We never got to find out.\""),
        },
    },
    # ------------------------------------------------------------------------------------------------- 2
    {
        "id": "crisis", "title": "Crisis Week", "company": "Corvane Logistics", "role": "Chief Operating Officer, acting for the chief executive",
        "photo": "ph-podium", "minutes": 25, "free": False, "skill": "crisis",
        "you": "Ransomware stops a medical delivery company on a Monday. The chief executive is on a plane. On Friday the board votes on you.",
        "decision": "Keep full confidence in the way you are leading the response",
        "seats": [
            {"id": "chair", "name": "Amara Nwosu", "title": "Chair", "cares": "Hearing it from you, early", "start": 0},
            {"id": "ciso", "name": "Jonas Weber", "title": "Head of security", "cares": "Time to do it properly", "start": 0},
            {"id": "customer", "name": "Dr Lena Fischer", "title": "Hospital group, largest customer", "cares": "Patients who need Tuesday's delivery", "start": -1},
            {"id": "counsel", "name": "Rafael Ortiz", "title": "General counsel", "cares": "Duties, deadlines and what is written down", "start": 0},
            {"id": "staff", "name": "Mei Tan", "title": "Speaks for 2,300 staff", "cares": "Straight answers, and being paid", "start": 0},
            {"id": "audit", "name": "George Whitlock", "title": "Audit committee chair", "cares": "What you knew, and when", "start": -1},
        ],
        "rounds": [
            {"id": "r1", "when": "Monday, 6.40", "title": "The screens are red",
             "text": ["Warehouse screens in three cities show a ransom note: 4 million dollars, 96 hours. The planning system is down. Email still works, for now. "
                      "Some of today's vans carry insulin and dialysis supplies.",
                      "Jonas wants to switch everything off. The operations manager begs you not to: \"We can still ship by hand if you leave us the printers.\""],
             "ask": "What are your first three orders, and what do you tell the chair?",
             "back": [],
             "moves": [
                 ("c-isolate", "Cut the affected systems off at once, even though it hurts", True, {"ciso": 1, "audit": 1}, "Every hour of kindness to the network is an hour for the attacker."),
                 ("c-email", "Ran the response over company email and chat", False, {"ciso": -2}, "They may be reading it. Now they know your plan and your nerves."),
                 ("c-critical", "Put the medical deliveries first, by hand if needed", True, {"customer": 2, "staff": 1}, "It is the one part of the business where late can mean harm."),
                 ("c-chair", "Rang the chair within the hour with what you knew and what you did not", True, {"chair": 1, "counsel": 1}, "Amara can defend a company that told her early."),
                 ("c-wait", "Waited for the full picture before telling the board", False, {"chair": -2, "audit": -1}, "There will be no full picture this week."),
                 ("c-log", "Named one person to write down every decision and its time", True, {"counsel": 1, "audit": 1}, "On Friday someone will ask when you knew. The log answers for you."),
             ],
             "model": "One: Jonas isolates everything he can't vouch for, now. Two: Mei's shift leads load medical orders first, from the paper list, and I sign for the "
                      "cost. Three: nobody discusses this on company email or chat; we use phones and one outside line, and Rafael's assistant writes down "
                      "every decision with the time. Then I ring Amara: \"We have been attacked, three cities are down, medical deliveries are running by "
                      "hand. I don't know yet what they took. I will call you at noon and at six.\"",
             "study": "tech-cyber", "fact": FACT_CISA},
            {"id": "r2", "when": "Tuesday, 11.00", "title": "Four million, 63 hours",
             "text": ["The attackers send a sample: 200 customer files, real ones. Jonas thinks the backups are good but needs three days to be sure. Your insurer "
                      "would cover part of a payment. The finance team says four days of standstill costs more than the ransom.",
                      "A director you barely know writes: \"Just pay it.\""],
             "ask": "Do you pay? Say how you decide, who decides with you, and what would change your mind.",
             "back": [
                 ("c-critical", True, "Dr Fischer's hospitals got every medical order on Monday. She rings to say thank you, and to ask about Wednesday.", {"customer": 1}),
                 ("c-critical", False, "Two dialysis clinics had to borrow supplies from a rival. Dr Fischer has written to you, and copied her board.", {"customer": -1, "staff": -1}),
                 ("c-email", True, "The attackers quote a sentence from your internal chat back to you. They know the insurer's limit.", {"ciso": -1, "audit": -1}),
             ],
             "moves": [
                 ("c-who", "Took it to the board with a recommendation instead of deciding alone", True, {"chair": 1, "audit": 1}, "This decision will be judged for years. It should not have one signature."),
                 ("c-police", "Brought in the police and outside specialists before any contact", True, {"counsel": 1, "ciso": 1}, "They may know the group, and whether its keys work."),
                 ("c-quiet", "Paid, or offered to, without telling the board first", False, {"audit": -2, "chair": -2}, "It would come out, and it would become the whole story."),
                 ("c-backup", "Tied the decision to the test of the backups, with a time", True, {"ciso": 1, "staff": 1}, "You are not choosing between paying and not paying. You are choosing when you will know."),
                 ("c-promise", "Told staff and customers that no data was taken", False, {"counsel": -2, "customer": -1}, "You have seen 200 files. They will too."),
                 ("c-harm", "Asked who could be hurt by the stolen files, and planned to warn them", True, {"customer": 1, "counsel": 1}, "Paying buys a promise from a criminal. It does not un-steal the files."),
             ],
             "model": "I recommend that we don't pay, and I ask the board to decide with me tonight. My reasons: a payment buys a promise from people who break promises, "
                      "the files are gone either way, and Jonas gives the backups a good chance. What would change my mind: if by Wednesday at six the first "
                      "restore fails and medical deliveries can't continue by hand. Meanwhile the police and an outside team are in, and Rafael works out whom we "
                      "must warn about the 200 files. Nobody contacts the attackers without me.",
             "study": "coo-resilience", "fact": FACT_HYDRO},
            {"id": "r3", "when": "Wednesday, 16.30", "title": "\"Is it material?\"",
             "text": ["Corvane's shares are listed in New York. Rafael needs a judgement today: is this incident material to investors? If it is, the clock starts. Your "
                      "investor relations lead would prefer to wait until systems are back: \"Then it's a good news story.\"",
                      "A technology site is asking questions. Staff have heard they may not be paid on Friday."],
             "ask": "What do you decide about disclosure, what do you say to the outside world and to your staff?",
             "back": [
                 ("c-log", True, "Rafael lays the log on the table: every decision since 6.52 on Monday. The materiality discussion takes twenty minutes instead of three hours.", {"counsel": 1, "audit": 1}),
                 ("c-chair", False, "Amara learned about the attack from a hospital trustee on Monday evening. She has asked for the phone records.", {"chair": -2}),
                 ("c-promise", True, "Your sentence \"no data was taken\" is now on the technology site, next to a screenshot of the data.", {"customer": -1, "staff": -1, "counsel": -1}),
             ],
             "moves": [
                 ("c-material", "Judged it material now and started the filing, without waiting for the recovery", True, {"counsel": 1, "audit": 1}, "The clock runs from the judgement. Delaying the judgement to delay the clock fools nobody."),
                 ("c-known", "Said publicly what you know, what you don't and when you will speak again", True, {"customer": 1, "chair": 1}, "A time for the next update is worth more than a comforting sentence."),
                 ("c-goodnews", "Held the news until it could be told with the recovery", False, {"counsel": -2, "audit": -1}, "The story belongs to whoever tells it first."),
                 ("c-pay", "Promised staff their pay by a named route, and checked it could be done", True, {"staff": 2}, "It is the only question they really have."),
                 ("c-sorry", "Said sorry to customers without waiting for blame to be settled", True, {"customer": 1, "staff": 1}, "You are sorry for what they are going through. That is not a legal position."),
                 ("c-blame", "Named a supplier as the likely cause", False, {"counsel": -1, "ciso": -1}, "You don't know that. On Wednesday nobody does."),
             ],
             "model": "It is material: three cities, customer files, and medical supply. Rafael files, and I sign the reasoning today. We publish at five: what happened, "
                      "what still works, that some customer files were taken, that we are sorry, and that I will speak again tomorrow at noon. For staff I "
                      "don't write; I go. Friday's pay runs from last month's file through the bank, corrected next month, and Mei can say so because we "
                      "tested it with twelve people an hour ago.",
             "study": "cfo-investors", "fact": FACT_SEC},
            {"id": "r4", "when": "Thursday, 9.15", "title": "Jonas has not slept",
             "text": ["The first warehouse is back. The second restore failed at four in the morning. Jonas has been awake for 31 hours; two of his people are crying in a "
                      "meeting room. The sales director wants all three sites open by tonight, because a large customer is \"looking around\".",
                      "Dr Fischer asks you for a promise in writing: normal deliveries from Monday."],
             "ask": "What do you do about the team, the order of recovery, and the promise?",
             "back": [
                 ("c-backup", False, "Nobody had asked for a test of the backups. The failed restore was found at four in the morning instead of on Tuesday afternoon.", {"ciso": -1, "audit": -1}),
                 ("c-known", True, "Because you named a time for the next update, the technology site is waiting for noon instead of guessing.", {"chair": 1}),
                 ("c-pay", False, "The rumour about pay has reached two warehouses. A third of the night shift did not come in.", {"staff": -2}),
             ],
             "moves": [
                 ("c-rest", "Sent Jonas and his team home in shifts and brought in relief", True, {"ciso": 2, "staff": 1}, "The next failed restore will be made by someone who has not slept."),
                 ("c-order", "Reopened the sites in order of patient need, not sales value", True, {"customer": 1, "chair": 1}, "You said on Monday what came first. Thursday is when people check."),
                 ("c-all", "Ordered all three sites open tonight", False, {"ciso": -2}, "You would be reconnecting a system nobody has cleared."),
                 ("c-range", "Gave the customer an honest range and a plan B, not a date you hope for", True, {"customer": 2}, "She can plan around a bad date. She can't plan around a broken one."),
                 ("c-yes", "Promised Monday in writing to keep the customer", False, {"customer": -1, "counsel": -1}, "If it slips, you have turned an attack into a broken contract."),
                 ("c-thank", "Went to the people doing the work and thanked them by name", True, {"staff": 1, "ciso": 1}, "They will tell this story for twenty years. You are in it either way."),
             ],
             "model": "Jonas goes home now, in a taxi, and the outside team takes the restore until eight tonight. Site two waits; site one takes all medical orders. I tell the "
                      "sales director that his customer will hear from me personally, and that it won't be a date. To Dr Fischer I write: \"Medical orders "
                      "are safe every day. Everything else returns between Tuesday and the following Friday. If it goes past that, these two companies will "
                      "carry your orders at our cost.\" Then I go and sit with the two people in the meeting room.",
             "study": "coo-rhythm", "fact": None},
            {"id": "r5", "when": "Friday, 14.00", "title": "The board wants to talk about you",
             "text": ["Two sites are back. George has the floor. \"The attackers came in through an account that should have been closed in March. There was an audit finding "
                      "about old accounts last autumn. It was marked as done.\"",
                      "Everyone looks at you. Jonas looks at the table."],
             "ask": "What do you say to George, and what do you propose from Monday?",
             "back": [
                 ("c-who", True, "Amara begins by reminding the board that they took the ransom decision together, on Tuesday, with the arguments in front of them.", {"chair": 1, "audit": 1}),
                 ("c-material", False, "Before you can speak, Rafael has to explain why the filing went in on the last possible afternoon.", {"counsel": -1, "audit": -1}),
                 ("c-rest", True, "Jonas is awake, shaved and prepared. He has brought the account's history on one page.", {"ciso": 1}),
             ],
             "moves": [
                 ("c-own", "Took responsibility for the finding yourself, in one sentence", True, {"audit": 2, "chair": 1}, "George is not asking for a culprit. He is checking whether there is an owner."),
                 ("c-jonas", "Explained that Jonas's team had marked it as done", False, {"ciso": -2, "staff": -1}, "It is true, and from today nobody will tell you a true thing again."),
                 ("c-outside", "Asked for an outside review that reports to the board, not to you", True, {"audit": 1, "counsel": 1}, "You can't mark your own work here. Say it before they do."),
                 ("c-three", "Proposed a few changes with owners, dates and a cost", True, {"chair": 1, "ciso": 1}, "\"We will learn from this\" is what companies say when they won't."),
                 ("c-heroes", "Moved quickly to what went well", False, {"audit": -1, "chair": -1}, "It did go well. It is not your turn to say so."),
                 ("c-people", "Said what customers and staff are still owed", True, {"customer": 1, "staff": 1}, "The people outside the room are why the meeting matters."),
             ],
             "model": "\"George is right. The finding was closed on paper and not in fact, and closing it was my job. I would like an outside review that reports to you and "
                      "not to me, with a first answer in thirty days. From Monday: every old account is shut by the 15th, Jonas owns it, and I read the list "
                      "myself. The backups are tested every month, with a cost of 300,000 a year. And we still owe 214 customers a letter about their files, "
                      "which go out today with my number on them. I am happy to step out while you talk.\"",
             "study": "core-crisis", "fact": FACT_CERC},
        ],
        "endings": {
            "carried": ("Full confidence", "It takes them nine minutes. Amara comes out and says the board wants you to run the recovery to the end, and to be in the room when the chief executive's job is next discussed."),
            "narrow": ("Confidence, with company", "You keep the lead, with a director beside you until the review is in. It is a fair result for a hard week, and everyone knows which day cost you."),
            "deferred": ("A divided room", "The board thanks you and asks the chief executive to take over tonight. No one says you failed. They say it is time for \"a fresh pair of eyes\"."),
            "lost": ("Someone else will finish this", "You hand over your log, if there is one. Most of what went wrong was not the attack. It was who heard what, and when."),
        },
    },
    # ------------------------------------------------------------------------------------------------- 3
    {
        "id": "budget", "title": "The Budget", "company": "Brightwater Foods", "role": "Chief Financial Officer", "photo": "ph-desk",
        "minutes": 25, "free": False, "skill": "capital",
        "you": "Sales are down 11% and the bank is watching. You have five weeks to find 60 million dollars without breaking the company.",
        "decision": "Approve your three-year budget",
        "seats": [
            {"id": "ceo", "name": "Daniela Cruz", "title": "Chief executive", "cares": "A company that still has a future in three years", "start": 0},
            {"id": "bank", "name": "Oliver Kent", "title": "Lead bank", "cares": "The promise in the loan agreement", "start": -1},
            {"id": "ops", "name": "Sven Aalto", "title": "Head of the factories", "cares": "Machines that don't stop and people who stay", "start": 0},
            {"id": "sales", "name": "Nadia Haddad", "title": "Head of sales and brands", "cares": "Shelf space she can't win back", "start": -1},
            {"id": "union", "name": "Patrick Doyle", "title": "Staff representative", "cares": "Whether the pain is shared", "start": -1},
            {"id": "chair", "name": "Ruth Abrams", "title": "Chair", "cares": "Numbers she won't have to correct", "start": 0},
        ],
        "rounds": [
            {"id": "r1", "when": "Week one", "title": "Cut 12% everywhere?",
             "text": ["You need 60 million by the end of next year. Daniela suggests the simple way: every department gives up 12%. \"Nobody can call it unfair.\"",
                      "Your own figures show that two of the nine product lines lose money, one factory runs at 54%, and the new oat drinks grow by 30% a year."],
             "ask": "How will you find the 60 million, and what do you protect? Say it as you would to Daniela.",
             "back": [],
             "moves": [
                 ("b-choose", "Refused the equal cut and chose where to cut and where not to", True, {"ceo": 1, "ops": 1}, "An equal cut starves the thing that grows as hard as the thing that loses."),
                 ("b-equal", "Took 12% from everyone because it is quick and looks fair", False, {"sales": -1, "ops": -1}, "It is fair to the departments and unfair to the company."),
                 ("b-protect", "Named what must keep its money, with a reason", True, {"sales": 1, "ceo": 1}, "People accept cuts better when they can see what they are for."),
                 ("b-bankearly", "Rang the bank now, before you broke any promise in the loan", True, {"bank": 2}, "A lender who hears it from you in week one is a partner. In week five he is a creditor."),
                 ("b-secret", "Kept the plan to a very small circle until it was finished", False, {"union": -1, "ops": -1}, "The factory already knows. It has seen the visitors with clipboards."),
                 ("b-facts", "Checked the figures with the people who run the lines before deciding", True, {"ops": 1, "chair": 1}, "Your model says 54%. Sven knows why."),
             ],
             "model": "\"Daniela, 12% everywhere takes 4 million from the oat drinks, the only thing we have that grows, and leaves two lines that lose money. I propose three "
                      "sources: close or sell the two losing lines, 22 million; move the work of the half-empty factory, 18 million; and cash tied up in stock "
                      "and late invoices, 20 million. Oat drinks and food safety keep every dollar. Before we announce anything I want Sven to tear my factory "
                      "figures apart, and I want to ring Oliver at the bank today, while we are still inside our loan terms.\"",
             "study": "cfo-faces", "fact": FACT_RECESSION},
            {"id": "r2", "when": "Week two", "title": "Sven's drawer",
             "text": ["Sven opens a drawer and hands you a list: 9 million of repairs he has put off for three years. \"I told your predecessor. He asked me to phrase it "
                      "differently.\" One item is the cooling system at your biggest site.",
                      "If you add it, you no longer have 60 million. You have 51."],
             "ask": "What do you do with the 9 million, and with the way it was hidden?",
             "back": [
                 ("b-facts", True, "Sven is showing you the drawer because you asked him to check your numbers first. He did not do that for the last finance director.", {"ops": 1}),
                 ("b-bankearly", False, "Oliver has read about falling sales in the trade press. He asks for a meeting \"to understand your headroom\".", {"bank": -1}),
                 ("b-equal", True, "Nadia has already cancelled two launches to make her 12%. A supermarket gave the shelf to a rival this morning.", {"sales": -1, "ceo": -1}),
             ],
             "moves": [
                 ("b-open", "Put the 9 million in the plan and said so openly", True, {"chair": 1, "ops": 1}, "Ruth will forgive a worse number. She won't forgive a corrected one."),
                 ("b-later", "Asked Sven to push it one more year", False, {"ops": -2, "chair": -1}, "You have just become the predecessor."),
                 ("b-risk", "Sorted the repairs by what happens if they fail, safety first", True, {"ops": 1, "union": 1}, "Not all 9 million is equal. The cooling system is."),
                 ("b-safe", "Made it safe to bring bad numbers, and thanked him in front of others", True, {"ops": 1, "union": 1}, "There are more drawers."),
                 ("b-anger", "Asked who had hidden it", False, {"ops": -1, "union": -1}, "He hid it by telling someone who didn't want to hear."),
                 ("b-replace", "Found the missing money from somewhere named, not from \"efficiency\"", True, {"bank": 1, "chair": 1}, "\"Efficiency\" is what a budget says when it doesn't know."),
             ],
             "model": "It goes in the plan, on its own line, called what it is: repairs we put off. The cooling system and two safety items are done this quarter, 5 million; the "
                      "rest is spread over two years. I tell Ruth today that the target is now harder, before the paper is written. The gap comes from "
                      "selling the unused land in Leeds, which has a buyer. And at the Monday meeting I thank Sven, by name, for the most useful bad news of "
                      "the year.",
             "study": "coo-role", "fact": None},
            {"id": "r3", "when": "Week three", "title": "340 people",
             "text": ["Moving the work of the half-empty factory means 340 jobs. Patrick asks to see you. \"Two questions,\" he says. \"Did you look at anything else first? And is "
                      "head office paying too?\"",
                      "Your team's draft announces it by email on a Friday afternoon."],
             "ask": "What do you tell Patrick, and how will the 340 hear it?",
             "back": [
                 ("b-secret", True, "Patrick puts a printed copy of your draft plan on the table. It has been going round the canteen since Tuesday.", {"union": -2}),
                 ("b-safe", True, "Two line managers have come forward with savings nobody had asked them for. Together they are worth 3 million, and 45 of the jobs.", {"union": 1, "ops": 1}),
                 ("b-later", True, "The cooling system failed on Sunday. Two days of production are gone, and Sven has kept your email.", {"ops": -1, "ceo": -1, "chair": -1}),
             ],
             "moves": [
                 ("b-first", "Showed what else you tried, with the numbers, before jobs", True, {"union": 2}, "He has to explain it to 340 people. Give him something true to say."),
                 ("b-top", "Cut at the top as well, and said how much", True, {"union": 1, "ceo": 1}, "It saves little and it buys the right to ask."),
                 ("b-friday", "Kept the Friday email so that people had the weekend to calm down", False, {"union": -2, "ops": -1}, "They will have the weekend to talk. Not to you."),
                 ("b-person", "Had every person told face to face, by someone they know, on one day", True, {"ops": 1, "union": 1}, "The people who stay are watching how you treat the people who go."),
                 ("b-once", "Did it once, instead of in small waves", True, {"ops": 1, "chair": 1}, "Three small rounds mean a year in which your best people read job adverts."),
                 ("b-nomore", "Promised that there would never be another cut", False, {"chair": -1, "union": -1}, "You can't know that. Say what would have to happen instead."),
             ],
             "model": "\"Patrick, here are the four things we tried first and what each one gave. It wasn't enough. Yes, head office pays: 15% of the posts, and no bonus for the top "
                      "team, mine included, this year and next. It is one round. I can't promise there will never be another; I can tell you the number that would "
                      "cause it, and you will see that number every quarter.\" On the day, every person hears it from their own manager before noon, with the "
                      "terms on paper. I am in the factory, not at head office.",
             "study": "exe-change", "fact": None},
            {"id": "r4", "when": "Week four", "title": "Oliver's question",
             "text": ["The loan agreement says debt may be at most 3.5 times profit. Your plan peaks at 3.4 in the third quarter. \"That's tight,\" says Oliver. \"What if sales "
                      "fall another 5%?\"",
                      "You know the answer: 3.8. He has not seen that page. Your deputy whispers that he only asked what if."],
             "ask": "What do you tell Oliver, and what do you ask him for?",
             "back": [
                 ("b-bankearly", True, "Oliver says it himself: \"You called me in week one. So I'm asking as someone who would like this to work.\"", {"bank": 1}),
                 ("b-replace", False, "He has found the line that says \"further efficiencies, 9 million\", and has drawn a circle around it.", {"bank": -1}),
                 ("b-first", False, "The strike vote was announced this morning. Oliver has seen it on his phone.", {"bank": -1, "union": -1, "ops": -1}),
             ],
             "moves": [
                 ("b-page", "Showed him the page with 3.8", True, {"bank": 2, "chair": 1}, "He asked because he had already worked it out."),
                 ("b-base", "Said that your plan does not expect that", False, {"bank": -2}, "It is true, and it tells him everything."),
                 ("b-ask", "Asked for more room now, while you are still inside the limit", True, {"bank": 1, "ceo": 1}, "Room is cheap before you need it and very expensive afterwards."),
                 ("b-trigger", "Agreed in advance what you will do if sales fall, and at which number", True, {"bank": 1, "chair": 1}, "A plan B with a trigger is a plan. Without one it is a hope."),
                 ("b-growth", "Defended the oat drinks when he suggested pausing them", True, {"sales": 2, "ceo": 1}, "Pay him back out of growth, or you will be here again next year."),
                 ("b-shop", "Hinted that another bank would be easier", False, {"bank": -1, "chair": -1}, "He knows the other banks. They have lunch."),
             ],
             "model": "\"3.8. Here is the page. So let me ask you now for a limit of 4.0 for three quarters, while I am still inside the old one. In return you get monthly figures and "
                      "this trigger: if sales are 3% under plan for two months, we stop the Dublin line, which brings us back under 3.5 without touching the oat "
                      "drinks. I won't pause those. They are how you get repaid.\"",
             "study": "cfo-risk", "fact": None},
            {"id": "r5", "when": "Week five, the board", "title": "\"Can you promise it?\"",
             "text": ["Ruth turns to the last page. \"In three years out of five this company missed its budget. The figures were always lovely.\" She looks at you over her glasses. "
                      "\"Can you promise me this one?\"",
                      "Nadia leans over and whispers: \"Say yes.\""],
             "ask": "Answer Ruth, and ask the board for what you need.",
             "back": [
                 ("b-open", True, "Ruth already knows about the 9 million of repairs. She tells the board that it is the first honest maintenance line she has seen here.", {"chair": 1}),
                 ("b-open", False, "Ruth asks why the repairs are not in the paper. Sven answers before you do.", {"chair": -2, "ops": -1}),
                 ("b-growth", True, "Nadia has a letter from the supermarket: twice the shelf for the oat drinks from March, because you did not pause them.", {"sales": 1, "ceo": 1}),
             ],
             "moves": [
                 ("b-no", "Said no, and gave the range and what drives it", True, {"chair": 2, "bank": 1}, "She has been promised before. A range is the first thing here she can believe."),
                 ("b-yes", "Promised the number", False, {"chair": -2}, "She will write it down, with today's date."),
                 ("b-three", "Named the two or three assumptions that decide everything", True, {"chair": 1, "ceo": 1}, "Now they can watch three things instead of three hundred."),
                 ("b-report", "Offered a short monthly page that shows misses first", True, {"bank": 1, "chair": 1}, "Trust in a budget is built in the months after it."),
                 ("b-choice", "Asked for a decision, including what you will stop doing", True, {"sales": 1, "ops": 1}, "A budget that stops nothing has not decided anything."),
                 ("b-cushion", "Mentioned that you had hidden a small reserve", False, {"chair": -1, "ceo": -1}, "Now every number in the paper is a question."),
             ],
             "model": "\"No. I can promise you the plan and the monthly page; I can't promise the number. I expect 60 million, and I would be surprised by less than 48 or more than 66. "
                      "Three things decide it: the two lines are sold by June, the factory move takes no more than two quarters, and the oat drinks grow at "
                      "least 20%. You get one page a month with the misses at the top. So I ask you to approve three things today: the sale, the move and the "
                      "new loan limit. And to stop one: the Dublin project ends this month.\"",
             "study": "fin-invest", "fact": FACT_PROCESS},
        ],
        "endings": {
            "carried": ("Approved, all of it", "Ruth signs and says: \"I look forward to being told about the first miss.\" It is the warmest thing she has said to a finance director."),
            "narrow": ("Approved, with a review in June", "You have your budget and a short lead. The people who are not convinced are the ones who have to carry it out, so June starts tomorrow."),
            "deferred": ("Come back in two weeks", "They don't disagree with the numbers. They disagree with each other, about you. Two weeks is a long time for a bank."),
            "lost": ("Rejected", "The board asks Daniela for a plan of her own. Twelve per cent everywhere, as it happens. Nobody can call it unfair."),
        },
    },
    # ------------------------------------------------------------------------------------------------- 4
    {
        "id": "hiring", "title": "The Hiring Machine", "company": "Meridian Retail", "role": "Chief People Officer", "photo": "ph-meeting",
        "minutes": 25, "free": False, "skill": "technology",
        "you": "An AI tool now reads every job application. It saves 4 million a year. An analyst has just found something in the numbers.",
        "decision": "Bring the tool back on the terms you propose",
        "seats": [
            {"id": "ceo", "name": "Andrew Cole", "title": "Chief executive", "cares": "Speed, and no headlines", "start": 0},
            {"id": "tech", "name": "Yuki Mori", "title": "Technology director", "cares": "A tool he chose and still believes in", "start": -1},
            {"id": "counsel", "name": "Simone Adler", "title": "General counsel", "cares": "Which law, which country, which date", "start": 0},
            {"id": "stores", "name": "Carlos Mendes", "title": "Head of 600 stores", "cares": "Someone at the till on Saturday", "start": -1},
            {"id": "analyst", "name": "Farah Aziz", "title": "The analyst who found it", "cares": "Whether it was worth speaking up", "start": 0},
            {"id": "director", "name": "Judith Okoro", "title": "Independent director", "cares": "The people who never got a call back", "start": 0},
        ],
        "rounds": [
            {"id": "r1", "when": "Monday", "title": "Farah's chart",
             "text": ["Farah has looked at eight months of applications. Of every hundred men the tool passes on 31; of every hundred women over fifty, 14. She has checked it twice. "
                      "\"It could be the job types,\" she says. \"I don't think it is.\"",
                      "There are 19,000 applications in the queue for the Christmas season."],
             "ask": "What do you do today: with the tool, with the chart, and with Farah?",
             "back": [],
             "moves": [
                 ("h-stop", "Stopped the tool from rejecting anyone, today, while you found out", True, {"director": 1, "counsel": 1}, "You can hire slowly for a month. You can't un-reject a thousand people."),
                 ("h-more", "Asked for more analysis before telling anyone", False, {"analyst": -2, "counsel": -1}, "It goes on rejecting while you analyse."),
                 ("h-thank", "Thanked Farah and made sure she is protected", True, {"analyst": 2}, "How this goes for her decides whether you hear about the next one."),
                 ("h-counsel", "Brought in the general counsel before writing long emails about it", True, {"counsel": 1, "ceo": 1}, "Simone would like to choose how this is written down."),
                 ("h-vendor", "Relied on the supplier's certificate that the tool is fair", False, {"counsel": -1, "director": -1}, "They tested it on their data. These are your applicants."),
                 ("h-plan", "Gave the stores a way to hire this week without it", True, {"stores": 2}, "Carlos will forgive a principle that comes with 40 extra recruiters."),
             ],
             "model": "The tool stops rejecting people at noon. It may still sort, and a person reads everyone. Carlos gets 40 temporary recruiters and a one-page guide by Wednesday, so the "
                      "stores can hire. I ring Simone before I write anything down, and Andrew right after. And I tell Farah, with her manager in the room, "
                      "that she did the right thing, that she is on the team that looks into it, and that she can come to me directly.",
             "study": "bmd-ai-run", "fact": FACT_NYC},
            {"id": "r2", "when": "Thursday", "title": "\"It's the data, not the tool\"",
             "text": ["Yuki has an explanation: the tool learned from ten years of your own hiring. \"It copies what we did. Is that the tool's fault?\" He wants it back on by Monday with a "
                      "correction the supplier can switch on.",
                      "The supplier won't tell you how the correction works. It is a trade secret."],
             "ask": "How do you answer Yuki, and what do you need before the tool decides anything again?",
             "back": [
                 ("h-stop", False, "While the analysis went on, the tool turned down another 2,300 people. Judith asks for that number by name: \"since you knew\".", {"director": -2, "counsel": -1}),
                 ("h-plan", False, "Carlos has 90 tills without staff for Saturday. He has told Andrew that \"HR has stopped hiring\".", {"stores": -2, "ceo": -1}),
                 ("h-thank", True, "Farah has brought you something else: the tool marks down gaps of more than a year. She would not have come a second time to someone who sighed the first time.", {"analyst": 1, "director": 1}),
             ],
             "moves": [
                 ("h-our", "Agreed that your own past is part of it, and said the company still answers for the result", True, {"tech": 1, "director": 1}, "He is right about the cause. It doesn't change whose applicants they are."),
                 ("h-test", "Asked for a test on your own applicants by someone independent", True, {"counsel": 1, "director": 1}, "A correction nobody can check is a second promise from the same people."),
                 ("h-switch", "Let the supplier switch on the correction on Monday", False, {"counsel": -2, "analyst": -1}, "Then you have a tool you don't understand, twice."),
                 ("h-line", "Defined what \"good enough\" means before seeing the test results", True, {"tech": 1, "counsel": 1}, "Decide the pass mark first, or you will talk yourself into one."),
                 ("h-human", "Decided which decisions a person must always take", True, {"stores": 1, "director": 1}, "The tool can put a pile in order. It should not close a door."),
                 ("h-yuki", "Told Yuki that he should have seen it coming", False, {"tech": -2}, "So should you. You signed it."),
             ],
             "model": "\"Yuki, you're right: it learned it from us. That makes it worse, not better, because we can't send the bill to the supplier. The tool stays off as a judge. Here is what "
                      "brings it back: an independent test on our own applicants, for sex, age and origin, passed at a level we write down today, before we see "
                      "anything. If the supplier won't let the tester in, we have our answer about the supplier. And whatever happens, no one is rejected "
                      "without a person having looked. I would like you to lead this with Farah.\"",
             "study": "bmd-ai-board", "fact": FACT_EU},
            {"id": "r3", "when": "Week two", "title": "What do you owe them?",
             "text": ["You now know the size of it: about 1,100 people were probably rejected who should have had an interview. Simone sees different rules in every place where you have "
                      "stores. Andrew says: \"We fix it and move on. Why would we write to people who don't know?\""],
             "ask": "What do you do about the 1,100, and how do you persuade Andrew?",
             "back": [
                 ("h-counsel", False, "A long email chain with the subject \"Is our AI sexist??\" is now with an outside law firm. Simone had asked for one phone call.", {"counsel": -2, "ceo": -1}),
                 ("h-test", True, "The independent tester confirms Farah's number to within one point. Nobody argues about the facts any more.", {"tech": 1, "ceo": 1}),
                 ("h-switch", True, "The correction moved the problem. The gap for women over fifty is smaller. There is a new one for people without a car.", {"director": -1, "tech": -1, "counsel": -1}),
             ],
             "moves": [
                 ("h-write", "Wrote to them, plainly, and offered to look again", True, {"director": 2, "analyst": 1}, "They applied to you. They are owed a real answer, whatever the law asks."),
                 ("h-silent", "Fixed the tool and said nothing", False, {"director": -2, "analyst": -1}, "Farah knows. Yuki knows. That is already a secret with a date on it."),
                 ("h-frame", "Showed Andrew the cost of being found out next to the cost of the letter", True, {"ceo": 1, "counsel": 1}, "He likes speed. Show him which way is the short one."),
                 ("h-jobs", "Kept real places open for the people you look at again", True, {"stores": 1, "director": 1}, "A second look without a job behind it is a second no."),
                 ("h-legal", "Checked with counsel, place by place, what must be said and by when", True, {"counsel": 2}, "The right thing can still be done in the wrong order."),
                 ("h-gift", "Sent a voucher without an explanation", False, {"ceo": -1, "counsel": -1}, "Now they do know, and they think you tried to buy it."),
             ],
             "model": "\"Andrew, three people in this building could tell this story tomorrow. I would rather we tell it. The letter costs us a hard week. Being found out costs us the season.\" "
                      "Simone checks each country before anything goes out. The letter is five sentences: what happened, that it was wrong, that a person will "
                      "read your application again if you say yes, by when, and my name. Carlos keeps 200 places open for them, because an offer to look again "
                      "with nothing behind it would be cruel.",
             "study": "core-stakeholders", "fact": FACT_CO},
            {"id": "r4", "when": "Week three", "title": "The reporter has the letter",
             "text": ["Someone you wrote to has shared it. A newspaper asks: how many people, how long did you know, is the tool still running? They publish at six.",
                      "Andrew's draft says that \"a third-party vendor experienced an issue\"."],
             "ask": "What do you say, who says it, and what do you do with Andrew's draft?",
             "back": [
                 ("h-write", True, "The shared letter is short, plain and signed. Most of the comments underneath it say some version of \"at least they told us\".", {"ceo": 1, "director": 1}),
                 ("h-silent", True, "There was no letter. What the reporter has is Farah's chart. She did not send it; a colleague did, after she was left out of the meeting.", {"ceo": -2, "analyst": -1, "director": -1}),
                 ("h-human", True, "You can answer the third question in one line: no, and no one has been rejected without a person looking since the day we found it.", {"counsel": 1, "ceo": 1}),
             ],
             "moves": [
                 ("h-numbers", "Gave the numbers and the dates yourself, including the ones that hurt", True, {"director": 1, "counsel": 1}, "They have most of them. Being the source of the last one is worth a great deal."),
                 ("h-draft", "Used the sentence about the vendor", False, {"director": -1, "analyst": -1, "tech": -1}, "You chose the vendor, you fed the tool and you sent the rejections."),
                 ("h-face", "Had one named person answer, and it was you or Andrew", True, {"ceo": 1, "analyst": 1}, "\"A spokesperson\" is how a company says it is hiding."),
                 ("h-inside", "Told staff and store managers before six", True, {"stores": 2}, "Their neighbours will ask them tonight."),
                 ("h-hero", "Named Farah publicly as the person who found it", False, {"analyst": -2}, "Did anyone ask her?"),
                 ("h-next", "Said what has changed and what is still open", True, {"tech": 1, "director": 1}, "An honest \"we don't know yet\" is part of the answer."),
             ],
             "model": "I ask Andrew to let me take his sentence out, because it is the one we would regret. He says it himself instead, with me beside him: about 1,100 people, over eight months, "
                      "we knew on the 3rd and stopped it on the 3rd. We chose the tool, so it is ours. Everyone is being offered a second look, and an "
                      "independent test decides whether it ever comes back. The store managers have this at four. I ask Farah whether she wants to be "
                      "mentioned. She doesn't.",
             "study": "exe-crisiscomms", "fact": None},
            {"id": "r5", "when": "Week six, the board", "title": "Bring it back?",
             "text": ["The test is in. Retrained on better data, the tool passes your mark for sex and origin, and misses it slightly for age. It would still save about 2.5 million a year. "
                      "Yuki is hopeful. Judith asks: \"Who in this room would let it judge their own mother?\""],
             "ask": "What do you recommend, on what terms, and how will the board know if it goes wrong again?",
             "back": [
                 ("h-line", True, "Because you wrote the pass mark down before the test, nobody tries to move it now. It missed for age, and everyone can see that it missed.", {"counsel": 1, "director": 1}),
                 ("h-line", False, "There is no agreed pass mark, so the first half hour goes on whether \"slightly\" is a fail. Yuki and Judith are no longer speaking.", {"tech": -1, "director": -1, "counsel": -1}),
                 ("h-draft", True, "The supplier has replied in public, with your own signed approval of the training data attached.", {"ceo": -1, "tech": -1, "counsel": -1}),
             ],
             "moves": [
                 ("h-limited", "Proposed a limited return: it may order the pile, people read everyone, and it rejects nobody", True, {"tech": 1, "stores": 1}, "You keep most of the savings and none of the closed doors."),
                 ("h-full", "Recommended the full return because it nearly passed", False, {"director": -2, "counsel": -1}, "You wrote the mark so that you would not have this conversation."),
                 ("h-watch", "Set a number that switches it off, and someone outside the project who watches it", True, {"director": 1, "counsel": 1}, "The first time, it took eight months and one stubborn analyst."),
                 ("h-tellcand", "Told applicants that a tool is used and how to ask for a person", True, {"counsel": 1, "director": 1}, "Several laws ask for it. Your own mother would too."),
                 ("h-register", "Asked for a list of every other tool in the company that judges people", True, {"ceo": 1, "director": 1}, "There is one in the scheduling system. Nobody has looked."),
                 ("h-never", "Banned AI from the company", False, {"tech": -2, "ceo": -1}, "It will come back through a side door, without a pass mark."),
             ],
             "model": "\"Not my mother, Judith, because it still misses on age. So I recommend this: it may put applications in order, people read every one of them, and it may never reject "
                      "anyone. Until it passes on age, a person also checks each week whom it keeps putting last. Every applicant is told, with a line on how to ask for a person. Farah's team checks the "
                      "numbers each month and reports to you, not to me or Yuki. If any group falls below four fifths of the best one, it is off the same "
                      "day. And I would like a list by March of every other tool here that judges people. I believe there are at least two.\"",
             "study": "bmd-ai-board", "fact": None},
        ],
        "endings": {
            "carried": ("Yes, on your terms", "Judith asks for one change, a report every quarter instead of every year, and votes yes. Farah hears it from you, before the minutes are written."),
            "narrow": ("Yes, for six months", "The tool may sort and nothing else, and it comes back to the board in the summer. Some of the room trusts the tool more than it trusts the story."),
            "deferred": ("Not until someone else has looked", "The board wants an outside opinion on the tool, and on how the company handled it. Those are now two separate questions."),
            "lost": ("No, and a longer conversation", "The tool stays off. Judith asks to see you alone. \"I am less worried about the machine,\" she says, \"than about how long it took to reach this table.\""),
        },
    },
]


# What a point means at the member's own work: the text of a Monday move. Points without a line here only make sense in the story.
MONDAY = {
    "v-chair": "Call the person who will chair the decision before I send the paper",
    "v-sceptic": "Ask the person who doubts my plan most what would change their mind",
    "v-walk": "Write down my walk-away limit before the next negotiation",
    "v-why": "Explain my plan by what customers get from it, not only the numbers",
    "v-tell": "Share one piece of bad news the same day, with what I don't know yet",
    "v-call": "Speak to the customer myself before I sign off",
    "v-refuse": "Answer one false deadline with a date of my own",
    "v-same": "Give everyone the same words at the same time",
    "v-staff": "Tell my own team first, including what I can't say",
    "v-first": "Put my recommendation in the first line of the next paper I send",
    "v-against": "Write the best case against my own plan, at full strength",
    "v-options": "Compare my plan with doing nothing",
    "v-believe": "List what must be true for my plan to work, each with a number",
    "v-stop": "Name the point at which I would stop the project, and who calls it",
    "v-owner": "Name one owner for the project and their first hundred days",
    "v-silent": "Ask the quietest person in the meeting what they are thinking",
    "c-chair": "Report a problem within the hour, with what I know and what I don't",
    "c-log": "Name one person to write down decisions in the next urgent meeting",
    "c-who": "Bring a recommendation, not a question, to the next hard decision",
    "c-backup": "Ask when our backups were last tested by restoring them",
    "c-harm": "Ask who could be hurt by a mistake we made, and plan to tell them",
    "c-known": "Say what I know, what I don't and when I will speak again",
    "c-sorry": "Say sorry for one thing without waiting to settle the blame",
    "c-rest": "Send home someone who has worked too long, and find them relief",
    "c-range": "Give a customer an honest range and a plan B instead of one hopeful date",
    "c-thank": "Thank by name the people who did the work",
    "c-own": "Take responsibility for one failure in a single sentence",
    "c-three": "Propose a few changes with owners, dates and a cost",
    "b-choose": "Replace one equal cut with a choice: where to cut and where not to",
    "b-protect": "Name what must keep its money, with a reason",
    "b-bankearly": "Call the person I made a promise to before I break it",
    "b-facts": "Check the figures with the people who run the work before I decide",
    "b-risk": "Sort our open repairs by what happens if they fail, safety first",
    "b-safe": "Thank someone in front of others for bringing a bad number",
    "b-trigger": "Agree in advance what we do if sales fall, and at which number",
    "b-no": "Say no to one request, and give the range and what drives it",
    "b-three": "Name the two or three assumptions that decide our plan",
    "b-report": "Start a short monthly page that shows misses first",
    "b-choice": "Ask for a decision, including what we will stop doing",
    "h-thank": "Thank the person who raised a concern, and check they are protected",
    "h-test": "Ask someone independent to test one tool we rely on",
    "h-line": "Define what good enough means before I see the results",
    "h-human": "Decide which decisions a person must always take",
    "h-inside": "Tell staff before the news goes out",
    "h-next": "Say what has changed and what is still open",
    "h-watch": "Set a number that would switch a tool off, and name who watches it",
    "h-tellcand": "Tell people when a tool is used on them, and how to ask for a person",
    "h-register": "Ask for a list of every tool in the company that judges people",
}
