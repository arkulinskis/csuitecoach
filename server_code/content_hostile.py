"""The hostile board member (2026-12-27): eight decisions to defend in writing. Content only; the rules are in Hostile.py.

Every company and person here is INVENTED (the page says so on each one). A decision: id, title, company, role, minutes, free,
study (module id), director {name, title, line}, situation [paragraphs], ask, model (the decision, as somebody might defend it)
and replies: one ready answer per slot, used as the model reply to whichever three questions the rules asked.
Slots (each rule in Hostile.py names one): who, when, cost, wrong, reject, stop, know, people, dissent, plain. Never remove one:
the server tests check that every decision has all ten.
"""

DECISIONS: list = [
    {
        "id": "plant", "title": "Close the old plant", "company": "Tallis Ceramics", "role": "Chief Operating Officer", "minutes": 10, "free": True,
        "study": "exe-change", "photo": "ph-boardroom",
        "director": {"name": "Agnes Corrigan", "title": "Independent director, ran factories for 30 years",
                     "line": "She has closed two plants herself and regrets how she did one of them."},
        "situation": ["Tallis makes tiles in two plants. Northfield is 60 years old, employs 210 people and loses 4 million dollars a year. The newer plant "
                      "at Dell Road runs at 62% of its capacity and could take all the volume after 3 million of work.",
                      "Closing Northfield costs about 9 million in redundancy pay and clean-up. The lease ends in 14 months. The town has no other large employer. "
                      "Two customers buy a hand-finished line that only Northfield makes."],
        "ask": "What do you recommend to the board, and how will you do it?",
        "model": "Close Northfield over twelve months and move the volume to Dell Road, with one exception: the hand-finished line and 25 people move as a "
                 "team. It costs 12 million once and saves 4 million a year, so it pays back in three years. People at Northfield hear it from me, on site, "
                 "before anyone outside does. If Dell Road misses 90% on-time delivery two months running, the next line does not move. Repairing Northfield was the "
                 "other option: 14 million, and still a loss. I own this until the last line has moved.",
        "replies": {
            "who": "I own it. The Dell Road plant manager owns the transfer, line by line, and the HR director owns the offers to people. Each reports to me every Friday.",
            "when": "The board decides on 12 March. Staff hear it on 13 March at eight in the morning. The first line moves in June, the last in February, one month before the lease ends.",
            "cost": "12 million once: 9 for redundancy and clean-up, 3 for Dell Road. It saves 4 million a year, so we have our money back after three years.",
            "wrong": "If the saving is 3 million and not 4, payback takes four years instead of three. I would still do it. Below 2 million I would not.",
            "reject": "I looked at repairing Northfield: 14 million, and it would still lose a million a year. I looked at selling it: two talks, no offer. Waiting means deciding again in 14 months with the lease running out.",
            "stop": "If Dell Road falls below 90% on-time delivery two months in a row, the next line stays where it is until it recovers. I will show you that number every month.",
            "know": "I know the losses, the lease and the capacity: those are audited or measured. I am guessing how many of the 25 finishers will move. I have asked eleven of them, and seven said yes.",
            "people": "The 210 people at Northfield hear it from me, in the building, before the press and before Dell Road. The two customers get a call the same morning. The mayor gets one that afternoon.",
            "dissent": "Our sales director is against it. She thinks one of the two hand-finish customers will leave. She may be right, so I moved that line's transfer to the end.",
            "plain": "Close one of our two plants, move its work to the other, and pay the people we let go properly.",
        },
    },
    {
        "id": "price", "title": "Raise prices by 12%", "company": "Fenwick Payroll", "role": "Chief Commercial Officer", "minutes": 10, "free": True,
        "study": "cmo-pricing", "photo": "ph-meeting",
        "director": {"name": "Douglas Pell", "title": "Investor director, owns 18%",
                     "line": "He has heard three price plans fail and remembers the forecast from each."},
        "situation": ["Fenwick sells payroll software to 9,000 small firms for an average of 1,100 dollars a year. Prices have not moved in four years, while "
                      "costs went up by about 5% a year. Profit has fallen from 2.1 million to 0.7 million.",
                      "Each year 9% of customers leave. A test on 400 new customers at a 12% higher price sold just as well. Nobody has tested it on existing customers. "
                      "Your support team already answers a day late."],
        "ask": "What do you do about prices, and what do you tell the board to expect?",
        "model": "Raise prices 12% for new customers now, and for existing customers at renewal, starting with 1,000 of them in May. If fewer than 3 in 100 extra leave, "
                 "the rest follow from July. Full effect is about 1.1 million dollars a year before anyone leaves. I spend 150,000 of it on support first, because we "
                 "are asking people to pay more for a service that answers late. I ruled out another round of cost cuts: support is where it would show. "
                 "It is my decision and my name is on the letter.",
        "replies": {
            "who": "I decide the price. The head of support owns the answer times, and the finance director checks the leavers every Monday. The letter to customers has my name on it.",
            "when": "New customers pay the new price from 1 April. The first 1,000 existing customers renew in May. I bring you the result on 20 June, and the rest start on 1 July.",
            "cost": "9,000 customers at 1,100 dollars, plus 12%, is about 1.2 million a year if nobody leaves. I count on 1.1. Support costs 150,000 more, and that comes first.",
            "wrong": "If 10% more customers leave instead of 3%, the gain shrinks to about 100,000 dollars. That is why 1,000 customers go first and not 9,000.",
            "reject": "I rejected a new cheap plan: it would tempt people who now pay full price. I rejected cutting costs instead: we have done it twice, and support is where it shows.",
            "stop": "If more than 30 extra customers out of the first 1,000 leave, the other 8,000 stay on the old price until we know why.",
            "know": "I know new customers accept it: 400 of them did. I don't know what existing ones will do. That is the biggest guess in this plan, and the reason for the test in May.",
            "people": "Support and sales hear it first, with the reasons and ready answers. Then our 200 largest customers get a call, and then everyone gets a letter 60 days before renewal.",
            "dissent": "The head of support disagrees with the date. She wants the answer times fixed first. I met her halfway: two people start before the first letter goes out.",
            "plain": "Charge 12% more, new customers first, a thousand old ones next, everyone else only if those stay.",
        },
    },
    {
        "id": "breach", "title": "Tell the customers today", "company": "Oriel Clinics", "role": "Chief Executive", "minutes": 10, "free": False,
        "study": "tech-cyber", "photo": "ph-podium",
        "director": {"name": "Ruth Amadi", "title": "Audit committee chair, former judge",
                     "line": "She will ask you the question she would ask under oath."},
        "situation": ["Oriel runs 22 private clinics. On Tuesday night somebody copied a file from the booking system. It holds names, phone numbers and appointment types "
                      "for about 31,000 patients. Whether test results were in it will take five days to find out.",
                      "Your lawyer advises waiting until the facts are complete. The head of the clinics has already heard two patients ask about it. "
                      "It is Thursday morning."],
        "ask": "What do you do today, and how do you defend it to the board?",
        "model": "Tell the 31,000 patients today what we know, what we don't, and when we will write again: Tuesday. The regulator hears it before noon. The booking system "
                 "is closed to outside access until two people have checked it. It costs us a hard week. Waiting five days would cost us their trust, because two patients already know. "
                 "The search costs 180,000 dollars. The other option was silence until Tuesday. My name is on the letter, and I take the questions.",
        "replies": {
            "who": "I sign the letter and take the questions. Our head of technology owns the search, with an outside team that started last night. The lawyer checks every sentence for accuracy, not for comfort.",
            "when": "The regulator before noon. The patients by four this afternoon. A second letter on Tuesday at ten, even if all it says is that we need two more days.",
            "cost": "The outside team costs 180,000 dollars. A phone line for two weeks costs 60,000. I have not put a number on patients who leave, and I will not pretend I have one.",
            "wrong": "If test results were in the file, this gets much worse, and our letter today will have said so. If they were not, we frightened people for five days. I choose that mistake.",
            "reject": "The other option was to wait until Tuesday for the full facts. Two patients already know. By Tuesday they would have read it somewhere else.",
            "stop": "If the outside team finds that the attacker is still inside, we close booking completely and the clinics go back to paper the same hour.",
            "know": "We know which file was copied and when. We don't know who did it, or whether test results were in it. The letter says both, in those words.",
            "people": "The 22 clinic managers at one o'clock, so nobody at a front desk learns it from a patient. Then the patients. The press gets the same text as the patients, after them.",
            "dissent": "Our lawyer disagrees and has put it in writing. He fears we will have to correct ourselves. I think we will, once, and I prefer that to silence.",
            "plain": "Tell people today what was taken, and tell them on Tuesday what else we found.",
        },
    },
    {
        "id": "hire", "title": "The outsider or the deputy", "company": "Marlowe Grid", "role": "Chief Executive", "minutes": 10, "free": False,
        "study": "chro-succession", "photo": "ph-chro",
        "director": {"name": "Henrik Vance", "title": "Chair of the nominations committee",
                     "line": "He was the runner-up for a top job once and knows what happened next."},
        "situation": ["Marlowe runs regional power lines. Your finance chief leaves in ten weeks. Her deputy, Lena, has been there for nine years, knows every regulator by name "
                      "and has never led a refinancing. A search firm offers Paul, who has led three, at listed companies, and costs 40% more.",
                      "A 600 million dollar loan must be renewed in 16 months. Lena has told HR that she will leave if she is passed over again."],
        "ask": "Whom do you appoint, and on what terms?",
        "model": "Appoint Lena from 1 March, and hire an experienced adviser for the refinancing only: 12 months, 250,000 dollars. The company knows how to find somebody "
                 "for one loan. It does not know how to replace nine years with the regulators. In September we look at three things together: the closing time, the lender "
                 "talks and her team. If two of the three are off track, I come back to you with a different answer. I ruled out Paul because he is better at one task "
                 "that lasts a year. This choice is my decision.",
        "replies": {
            "who": "Lena has the job, not the adviser. He reports to her. I meet her every week until the loan is signed, and the audit chair has agreed to meet her once a month.",
            "when": "She starts on 1 March, three weeks before the handover ends. The adviser starts the same day. We look at it properly on 15 September, seven months before the loan is due.",
            "cost": "The adviser costs 250,000 dollars once. Paul would cost about 200,000 more every year, plus the search fee, plus a new deputy when Lena goes.",
            "wrong": "If I am wrong about Lena, we find out in September with seven months left. That is tight, and it is why the lenders meet both of them from day one.",
            "reject": "I said no to Paul. He is better at one task that lasts a year. I also said no to an interim: the lenders would see a company that can't decide.",
            "stop": "Two of three off track in September: accounts closed within eight days, two lenders in writing, and nobody leaving her team. Then I bring you another name.",
            "know": "I know how she works with regulators: I have watched it for four years. I don't know how she holds up against a bank. Nobody does, and she says so too.",
            "people": "Lena first, from me, today after this meeting. Then Paul, by phone, before he hears it from the search firm. Then her team, together with her.",
            "dissent": "The finance chief who is leaving would pick Paul. She thinks the loan is the whole job for the next year. I think it is a quarter of it.",
            "plain": "Give the job to the person who is here, and rent the one skill she has not had time to learn.",
        },
    },
    {
        "id": "market", "title": "Leave the third country", "company": "Kestrel Foods", "role": "Chief Executive", "minutes": 10, "free": False,
        "study": "ceo-capital", "photo": "ph-window",
        "director": {"name": "Marta Quiroga", "title": "Independent director, backed the expansion",
                     "line": "She argued for going in. She would like to know why she was wrong."},
        "situation": ["Kestrel sells chilled meals in three countries. The third one opened four years ago. It has taken 38 million dollars, sells 11 million a year and lost "
                      "5 million last year. The local team says two more years and 9 million will bring it to break even.",
                      "At home, a new factory line would cost 8 million and is sold out before it is built. There is money for one of the two. 140 people work in the third country."],
        "ask": "What do you recommend, and how do you defend it to the people who chose the expansion?",
        "model": "Leave the third country by the end of September and build the line at home. The 38 million is gone whatever we decide today. The next 8 million earns more "
                 "at home, where the orders already exist. I will look for a buyer until the end of June and then close in order: people first, suppliers paid, shops told in time. "
                 "I looked at keeping one city and rejected it, because the cold trucks are half the loss.",
        "replies": {
            "who": "I recommended staying a year ago, so this is mine to say. Our country head runs the closure and has a bonus for staying until the last day. The finance director runs the sale.",
            "when": "We look for a buyer until 30 June. If there is none, the last delivery is on 31 August and we are out by 30 September. The new line at home starts in January.",
            "cost": "Closing costs about 6 million: 3.5 for people, 2.5 for leases and stock. Staying costs 9 million, plus the 8 million we would not spend at home.",
            "wrong": "If the local team is right, we walk away from a business that breaks even in two years. At 11 million of sales, breaking even is still worth less than a full line at home.",
            "reject": "I rejected a smaller version with one city: it still needs the cold trucks, and those are half the loss. I rejected a partner: we asked four, and none would share the losses.",
            "stop": "A buyer who takes at least 100 of the 140 people changes the plan. A written order for 8 million a year would too. Nothing else on the table does.",
            "know": "I know what it has cost and what it sells. The break-even date is a guess that has moved twice, by a year each time. I no longer rely on it.",
            "people": "The 140 people hear it from me, in the country, the morning after you decide. The shops hear it the same day. Nobody learns it from an announcement here at home.",
            "dissent": "The country head disagrees. He says sales grew 20% last year. That is true, and the loss grew as well.",
            "plain": "Stop spending in a country that loses money, and spend it where customers are already waiting.",
        },
    },
    {
        "id": "ai", "title": "Let the machine answer", "company": "Bramley Insurance", "role": "Chief Operating Officer", "minutes": 10, "free": False,
        "study": "bmd-ai-run", "photo": "ph-desk",
        "director": {"name": "Colm Reddy", "title": "Risk committee chair, engineer",
                     "line": "He does not ask if it works. He asks how you would notice that it doesn't."},
        "situation": ["Bramley handles 90,000 small claims a year. A vendor's system can decide the simplest 40% within a minute. In a trial on 2,000 old claims it agreed with "
                      "your people 96 times out of 100. Among the claims it refused, one in nine was wrong.",
                      "Today a customer waits eleven days. The vendor wants a three-year contract at 1.2 million dollars a year. 60 people do this work now."],
        "ask": "Do you switch it on? Defend how you would do it.",
        "model": "Switch it on for approvals only. It may say yes to a simple claim; it may never say no. Every refusal goes to a person, because one wrong refusal in nine "
                 "is not a rate I would accept for my own claim. One year, not three. A person checks 200 of its decisions every week, and the board sees the error rate each month. "
                 "It starts in one office on 1 May and costs 1.2 million for the year. If more than 3 of the 200 are wrong, it goes off that day. The head of claims owns "
                 "every decision it makes. Hiring 20 more people was the other option, and it costs more.",
        "replies": {
            "who": "The head of claims owns every decision it makes, exactly as if a person on her team had made it. Not the vendor, and not the technology department.",
            "when": "The first office starts on 1 May with 500 claims a week. If the weekly check stays clean for eight weeks, the other offices follow in July.",
            "cost": "1.2 million for one year, and 90,000 for the people who check it. Nobody loses their job this year. The gain is time: from eleven days down to one for 36,000 customers.",
            "wrong": "4 decisions in 100 differ from ours. On 36,000 claims that is 1,440 a year. Approving some we would have refused costs about 300,000 dollars. I can live with that. Wrong refusals I can't.",
            "reject": "I rejected letting it refuse claims, and I rejected the three-year contract. Hiring 20 more people would also get us to five days, for 1.4 million a year.",
            "stop": "If the weekly check finds more than 3 wrong approvals in 200, it goes off that day and people take over. We practise that once before we start.",
            "know": "I know how it did on 2,000 old claims. I don't know how it does on new ones, on storm days, or when people learn what it likes to hear.",
            "people": "The 60 people in claims hear it first, with the promise about their jobs in writing. Customers are told in the first line of the letter that a machine decided and how to reach a person.",
            "dissent": "Our legal counsel would wait for clearer rules. I share the worry about refusals. That is why the machine is not allowed to make any.",
            "plain": "The machine may say yes to small claims, and only a person may say no.",
        },
    },
    {
        "id": "dividend", "title": "Cut the dividend", "company": "Ostrander Rail Parts", "role": "Chief Financial Officer", "minutes": 10, "free": False,
        "study": "cfo-investors", "photo": "ph-cfo",
        "director": {"name": "Beatrice Holm", "title": "Represents the founding family, 31%",
                     "line": "The dividend pays for three households. She will not mention it."},
        "situation": ["Ostrander has paid a dividend every year for 26 years. This year it would be 14 million dollars. Free cash will be about 9 million. The loan agreement limits "
                      "debt to 3 times yearly earnings, and you stand at 2.8.",
                      "A large customer has pushed an order worth 20 million of sales into next year. The order is signed. The shares are held by people who bought them for the dividend."],
        "ask": "What dividend do you recommend, and how do you defend it?",
        "model": "Pay 6 million instead of 14, and say why on the same day. Paying 14 means borrowing 5 to do it and going past the bank's limit if one more order slips. "
                 "6 million leaves us 3 million of our own cash. I announce it on 24 February with the results, and I take the questions. When debt is below 2.5 times earnings for two quarters, we go back to 14.",
        "replies": {
            "who": "I recommend it, the board decides it, and the chief executive and I tell shareholders together. The bank hears from me an hour later.",
            "when": "We announce it on 24 February with the results. We look at it again in August. If the pushed order is delivered by then, I expect to raise it.",
            "cost": "It takes 8 million out of our shareholders' pockets this year. Paying it would take 5 million out of the bank's, and that is the money with conditions.",
            "wrong": "If the pushed order comes early, we were too careful by 8 million and we can pay it in August. If one more order slips and we had paid, we would break the loan agreement.",
            "reject": "I looked at paying the full 14 and borrowing 5. I looked at paying nothing: we don't need to, and it would say something about us that is not true.",
            "stop": "Debt under 2.5 times earnings for two quarters brings back the 14 million. Debt over 2.9 means no August payment at all.",
            "know": "I know the cash we have and the limit we signed. I don't know when the pushed order lands. The customer says March, and said January before that.",
            "people": "The family first, from the chair, tonight. It's a third of the company, and they should not read it. Everyone else hears at the same minute, with the results.",
            "dissent": "The chief executive would pay 10. He worries about the share price in March. So do I, but I worry more about the bank in September.",
            "plain": "Pay out what we earned and not what we would have to borrow.",
        },
    },
    {
        "id": "safety", "title": "Stop the line", "company": "Varley Lifts", "role": "Chief Executive", "minutes": 10, "free": False,
        "study": "core-crisis", "photo": "ph-coo",
        "director": {"name": "Tobias Renn", "title": "Senior independent director, former regulator",
                     "line": "He has read many letters that began with the word 'abundance'."},
        "situation": ["Varley makes platform lifts for schools and clinics. A technician found a cracked bolt on two of 40 lifts he checked. Nobody has been hurt. 3,100 lifts have that bolt.",
                      "Checking them all takes seven weeks and costs 2.6 million dollars. Your engineers think the crack needs years to become dangerous, and they will be sure in three weeks. "
                      "Your largest customer signs a new contract next Friday."],
        "ask": "What do you do about the 3,100 lifts, and what do you tell the customer before Friday?",
        "model": "Tell every owner today to stop using the lift until it is checked, and start with the 900 in schools and clinics where someone would be carried past it. Two in 40 "
                 "could mean 155 lifts. It costs 2.6 million and possibly a contract. The large customer hears it from me today, not after signing on Friday. "
                 "Waiting three weeks for the engineers was the other option, and only we would know about the risk. I sign the notice.",
        "replies": {
            "who": "I decide, and I sign the notice. The service director sends out the technicians. The chief engineer may stop any lift on her own word, without asking me.",
            "when": "The notice goes out today by three. The first 900 lifts are checked within 14 days, all 3,100 within seven weeks. I report every Friday, with the number of cracks found.",
            "cost": "2.6 million for the checks, about 400,000 for new bolts, and possibly one contract. We have 11 million in cash. We can pay for this. We could not pay for the other outcome.",
            "wrong": "If the engineers are right, we spent 3 million on a crack that needed years. If they are wrong and we waited three weeks, somebody could be hurt on a lift we knew about.",
            "reject": "Waiting three weeks for the test was the other option. We would be asking 3,100 owners to take a risk that only we knew about.",
            "stop": "If the test shows the bolt holds for ten years, we stop the rush and change the rest at the yearly service. I would tell the owners that on the same day.",
            "know": "I know two of 40 were cracked. I don't know if those 40 are typical: they were all from one year. That could make the real number lower, or higher.",
            "people": "The owners first, by phone and in writing, with a sheet for the person who has the key. Then the regulator, within the hour. Then our large customer, from me.",
            "dissent": "Our chief engineer is against a stop. She would check within a month. I have asked her to say it here, to you, in her own words.",
            "plain": "Nobody uses the lift until we have looked at the bolt.",
        },
    },
]
