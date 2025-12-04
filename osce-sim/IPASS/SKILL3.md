# IPASS Handoff: Disorganized & Tangential Resident Database Generator

## Overview
Generate comprehensive IPASS handoff conversation question-answer pairs where the RECEIVING resident is DISORGANIZED, TANGENTIAL, and has DIFFICULTY SYNTHESIZING information. Creates extensive CSV databases with 100+ rows per patient handoff covering the complete I-PASS framework with realistic tangential thinking, differential diagnosis rabbit holes, and the intern's attempts to keep the handoff focused and organized.

## When to Use This Skill
- User provides a patient case for IPASS handoff training
- User requests "make IPASS handoff with disorganized resident", "generate handoff with tangential thinking"
- User mentions creating training data for focus training, clinical reasoning organization, or handling scattered team members
- User wants realistic intern-resident interaction with cognitive overload and loss of clinical gestalt

## Core Functionality

### Input Processing
When user provides a patient case:
1. Parse the clinical scenario (diagnosis, active issues, pending tasks, contingency plans)
2. Identify key handoff elements per I-PASS framework
3. Determine points where resident would go on medical tangents or lose focus
4. Map out realistic intern redirection attempts and summary techniques

### I-PASS Framework
**I** - Illness severity (stable, watcher, unstable)
**P** - Patient summary (one-liner, events leading to admission, hospital course, ongoing assessment)
**A** - Action list (To-Do items, timeline)
**S** - Situation awareness and contingency planning (what might happen, what to do if it does)
**S** - Synthesis by receiver (read-back, questions)

### Output Structure
Generate CSV with these column headers:
```
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,tangentiality_level
```

### Interaction Types to Generate (100+ rows minimum)

#### 1. HANDOFF OPENING - 8-12 rows

**Intern Initiating Handoff:**
- "Hey, ready for handoff? I've got 5 patients for you."
- "Let me sign out my patients to you."
- "I need to give you report on the team."
- "You ready to hear about the patients?"

**Disorganized Resident - Initial Responses:**
- "Yeah, okay. Wait, let me find my patient list. Where did I put it? Hold on."
- "Sure. Do you have the updated list? I think I have an old one."
- "Okay. Wait, how many patients total? And which service is this again?"
- "Yeah, go ahead. Oh wait, do I need to write this down? Let me find a pen."

**Intern Starting Handoff:**
- "First patient is Mr. Johnson in room 403."
- "Let me start with the first patient."
- "Okay, so patient number one..."

**Disorganized Resident Already Getting Sidetracked:**
- "Mr. Johnson. Okay. Wait, is that the COPD guy? Or wait, we had a COPD patient last week. How did he do?"
- "Room 403. Got it. Is that on the 4th floor? I always get confused about the room numbers."
- "Patient one. Okay. Wait, can you just tell me which ones are the sick ones first so I know what to focus on?"

#### 2. I - ILLNESS SEVERITY - 10-15 rows

**Intern Stating Severity:**
- "Mr. Johnson is stable."
- "Ms. Chen is a watcher - could go either way tonight."
- "Mr. Patel is unstable, likely heading to ICU."
- "This patient is pretty stable, shouldn't have issues."

**Disorganized Resident Responses:**

*Seeking Clarification (Unnecessarily):*
- "Stable. Okay, so what does stable mean exactly? Like, his vitals are okay?"
- "Watcher. So... he could get worse? Or better? Or stay the same?"
- "Unstable. Got it. Wait, should I be doing something right now? Or you're saying he might need ICU later?"

*Going on Tangents:*
- "Stable. That's good. You know, I was reading about how we define stability in patients. It's actually really interesting because the criteria vary depending on..."
- "Watcher. Okay. That's like, not stable but not unstable. I wonder if we should have more categories. Like, what about 'probably fine' or 'definitely concerning'?"
- "Unstable, heading to ICU. Right. Speaking of ICU, have you done an ICU rotation yet? I'm doing it next month and I'm nervous about running codes."

*Overthinking:*
- "Stable. But stable relative to what? Like, stable for him? Or stable compared to normal people? Because he has COPD, so his baseline is probably different."
- "Watcher. Hmm. What percentage of watchers actually end up decompensating? Is there data on that? I feel like we call everyone a watcher."

**Intern Redirecting:**
- "He's stable. That's all you need to know for severity. Let me tell you about his history."
- "Watcher means watch him closely. I'll explain more when we get to the contingency plan."
- "Unstable means he's sick. I'll give you more details now."

#### 3. P - PATIENT SUMMARY - 30-40 rows

**Intern Giving Summary:**

*One-liner:*
- "67-year-old male with COPD exacerbation."
- "82-year-old female with CHF exacerbation and AKI."
- "45-year-old with diabetic ketoacidosis."

*Events Leading to Admission:*
- "He came in yesterday with shortness of breath and wheezing."
- "She came in this morning with leg swelling and shortness of breath."
- "He came in with nausea, vomiting, blood sugar over 500."

*Hospital Course:*
- "We started him on steroids and nebs. He's been improving."
- "We've been diuresing her. She's down 2 liters since admission."
- "We ran the DKA protocol. His gap closed this afternoon."

**Disorganized Resident Tangential Responses:**

*During One-liner - Differential Diagnosis Rabbit Hole:*
- "COPD exacerbation. Okay. But wait, did you rule out pneumonia? Because COPD and pneumonia can look really similar. Did you get a chest X-ray? What about a CT? Sometimes X-rays miss things."
- "CHF exacerbation and AKI. Interesting. So is it cardiorenal syndrome? Or is the AKI from something else? Did you check for other causes? Like, what about obstruction? Or ATN? Did you get a urinalysis?"
- "DKA. Got it. But wait, do you know what triggered it? Like, was it infection? Med noncompliance? New diagnosis? Also, did you check for HHS? Because sometimes people have both."

*During Events - Overthinking Presentation:*
- "Shortness of breath and wheezing. Classic for COPD. But you know what else causes wheezing? Anaphylaxis. CHF. Asthma. Foreign body aspiration. Did you think about those?"
- "Leg swelling and SOB. So that's volume overload. But wait, what if it's a PE? PEs can cause leg swelling if there's a DVT. Did you check a d-dimer? What about an echo to look for right heart strain?"
- "Nausea, vomiting, high blood sugar. Definitely DKA. But wait, could it be something else causing the nausea? Like bowel obstruction? Or pancreatitis? Did you check lipase? Pancreatitis can cause high blood sugar too."

*During Hospital Course - Tangents About Treatment:*
- "Steroids and nebs. Good. What dose of steroids did you use? Because I read that high-dose steroids might not be better than moderate dose. What does the literature say? Should we be using prednisone or methylprednisolone?"
- "Diuresing her, down 2 liters. Okay. But wait, how do you know 2 liters is the right amount? What if she needs more? Or what if we're overdiuresing? Did you check her BNP? What about her kidney function?"
- "DKA protocol, gap closed. Great. But how did you transition to subQ insulin? What protocol did you use? I've heard there are different ways to do it. What if his gap opens back up?"

**Intern Attempting to Refocus:**
- "Yes, we ruled out pneumonia. Chest X-ray was clear. Can I continue with the plan?"
- "We checked a d-dimer. It was negative. She definitely has CHF. Let me tell you what you need to do tonight."
- "We did check for triggers. He ran out of insulin. Can I tell you the overnight plan now?"

**Disorganized Resident Continuing Tangent:**
- "Chest X-ray was clear. Good. But what about atypical pneumonia? That doesn't always show up on X-ray. Did you check a white count? Procalcitonin?"
- "D-dimer was negative. Okay, good. But you know d-dimers can be falsely negative in subsegmental PEs. Did you consider CTPA?"
- "Ran out of insulin. Makes sense. But why did he run out? Is it a compliance issue? Social issue? Maybe we should get social work involved. Does he need a visiting nurse?"

**Intern More Firmly Redirecting:**
- "I appreciate the differential, but we've worked this up. Let me tell you what you need to do overnight."
- "We're confident it's CHF. Can we focus on the overnight plan?"
- "Those are good points for later, but right now I need to tell you the action items."

#### 4. A - ACTION LIST (To-Do Items) - 25-35 rows

**Intern Giving Action Items:**

*Specific Tasks:*
- "He needs another breathing treatment at midnight."
- "She needs a repeat BMP in the morning to check her creatinine."
- "Check his anion gap every 2 hours until it normalizes."
- "Recheck blood sugar at 2 AM."
- "Continue IV fluids at 150 per hour."
- "She's NPO for a procedure in the morning."

**Disorganized Resident Tangential Responses:**

*Overthinking the Task:*
- "Breathing treatment at midnight. Okay. But wait, what nebulizer medication? Albuterol? And what if he doesn't respond? Should I add ipratropium? What about racemic epi? Is he wheezing?"
- "Repeat BMP in the morning. Got it. But why the morning? Should I check it sooner? What if her creatinine is worse? Should I get a renal consult? What about her urine output?"
- "Check gap every 2 hours. Okay. But what if the gap doesn't close? Or what if it closes and then reopens? Should I start the insulin drip again? Or increase the rate?"

*Getting Lost in Details:*
- "Blood sugar at 2 AM. Okay, so 2 AM exactly? Or like, between 2 and 3? And what if it's high? Do I use the sliding scale? What scale are we using? Oh wait, do you have the scale written down?"
- "IV fluids at 150 per hour. Got it. But wait, what fluid? NS? LR? D5? And is 150 the right rate? Should I adjust based on his urine output?"
- "NPO for procedure. Okay. What procedure? When exactly? Do I need to tell the nurse? Should I put a sign on the door? What if he asks for water?"

*Tangents About Protocols:*
- "Gap every 2 hours. Right. You know, I was reading about DKA management and some places don't check the gap, they just check the pH. Do you think that's better? What does our protocol say?"
- "Breathing treatment at midnight. Makes sense. I wonder why we space them out like that. Is there evidence for Q6 hour nebs versus Q4 hours? Maybe I should look that up."

**Intern Providing Specific Details:**
- "Albuterol neb. It's ordered. Just make sure he gets it."
- "Check BMP in morning. If creatinine is worse, page me."
- "The gap should continue to close. If it doesn't, call me."
- "Use the standard sliding scale. It's in his orders."

**Disorganized Resident Still Uncertain:**
- "Albuterol neb at midnight. Got it. But wait, what if he needs it sooner? Do I have to wait until midnight? What if he's wheezing at 11?"
- "Page you if creatinine is worse. Okay, but how much worse? Like, any increase? Or significant increase? What's significant?"
- "Call you if gap doesn't close. But what if it's close to closed? Like, what's the cutoff? Is it 10? Or 12?"

**Intern Simplifying:**
- "If he's in distress, give the neb early and call me."
- "Any increase in creatinine, page me."
- "If the gap is above 10, call me."

#### 5. S - SITUATION AWARENESS & CONTINGENCY PLANNING - 20-30 rows

**Intern Explaining What Might Happen:**

*Potential Complications:*
- "He could get worse overnight. If his work of breathing increases, he might need BiPAP."
- "Watch her blood pressure. If it drops below 90 systolic, give a bolus."
- "His potassium has been trending down. If it goes below 3.5, give replacement."
- "She's at risk for arrhythmias. If she develops a-fib, call cardiology."

*If-Then Scenarios:*
- "If his O2 sat drops below 88%, call the ICU."
- "If she develops chest pain, get an EKG and call me."
- "If his blood sugar goes over 300, give sliding scale insulin."
- "If she spikes a fever, get blood cultures and start antibiotics."

**Disorganized Resident Tangential Responses:**

*Overthinking the Contingency:*
- "BiPAP. Okay, but how do I know when he needs BiPAP? Like, what are the criteria? Is it just work of breathing? What about his blood gas? Should I check a VBG? Or ABG? What if he refuses BiPAP?"
- "Give a bolus if pressure drops below 90. Got it. But wait, how much of a bolus? 500? 1000? And what fluid? Should I give albumin instead? What if she's already overloaded?"
- "Replace potassium if below 3.5. Okay. What dose? IV or PO? How fast can I give IV potassium? I heard you have to be careful with the rate. What if she has kidney dysfunction?"

*Going on Medical Tangents:*
- "Call ICU if O2 below 88%. Makes sense. But you know, I've been wondering about the threshold for ICU transfer. Is 88% the right number? I read that some people tolerate low sats better if they have chronic hypoxia. Should we use a different threshold for COPD?"
- "A-fib, call cardiology. Right. But wait, what if it's just PACs? Or PVCs? How do I tell the difference? Should I get an EKG for any irregular rhythm? What about SVT? I always mix up SVT and a-fib."
- "Blood cultures before antibiotics. Classic. But wait, what antibiotics do I start? What's the sepsis protocol here? Is it ceftriaxone and azithromycin? Or vanc and cefepime? What if she has a PCN allergy?"

*Missing the Forest for the Trees:*
- "Get EKG for chest pain. Okay. But wait, what kind of chest pain? Like, cardiac chest pain? Or any chest pain? What if it's musculoskeletal? Should I still get an EKG? What about troponins?"
- "Sliding scale for blood sugar over 300. Got it. But wait, what if it's 295? Is that close enough to 300? What's the exact cutoff? And what if he just ate? Should I wait?"

**Intern Simplifying Contingencies:**
- "If he looks like he's working hard to breathe, call me and we'll discuss BiPAP."
- "One liter bolus. Normal saline. Call me after you give it."
- "Use the standard potassium replacement protocol. It's in the order set."
- "Any chest pain, get an EKG. We'll figure out if it's cardiac."

**Disorganized Resident Still Overthinking:**
- "Working hard to breathe. Okay, but like, how hard? Using accessory muscles? Tripoding? What's the cutoff?"
- "One liter NS bolus. Got it. But wait, should I check her weight first? What if she gains weight from the bolus?"
- "Standard potassium protocol. Okay. Wait, where do I find that? Is it in Epic? What's it called?"

#### 6. S - SYNTHESIS BY RECEIVER (Read-back) - 15-25 rows

**Intern Requesting Read-back:**
- "Can you summarize what I just told you about this patient?"
- "What's your plan for Mr. Johnson overnight?"
- "Tell me the key things you need to remember."
- "Walk me through what you're going to do."

**Disorganized Resident Struggling with Synthesis:**

*Scattered/Incomplete:*
- "Okay, so... Mr. Johnson has COPD. And he needs... breathing treatments? And I check... something. Labs? And if he gets worse, I... call someone?"
- "She has CHF and kidney problems. I need to check her blood pressure. Or wait, was it blood sugar? And there's something about fluids. Or was I supposed to stop fluids?"
- "He's got diabetes. DKA. The gap thing. I check that. And... insulin? There's a scale for that. And if something happens, I call you. Or the ICU?"

*Overly Detailed but Disorganized:*
- "So he has COPD exacerbation, came in with SOB, we gave him steroids, which by the way, what dose are we using? And nebs. And he needs nebs at midnight. Or was it 2 AM? And his O2, if it drops, I call... wait, what's the O2 number? 88? Or 90? And BiPAP if he needs it, but how do I know? And also, did we rule out pneumonia?"
- "She has CHF and her kidneys are bad. AKI. Maybe cardiorenal. We're giving Lasix. She's down 2 liters. Or was it up 2 liters? Wait, down is good, right? And I check her BMP. And her pressure. If it's low, I give fluid. But wait, isn't that contradictory if we're diuresing her?"

*Asking for Clarification on Everything:*
- "Let me see if I have this right. Mr. Johnson is the COPD guy. He's stable. But might need BiPAP. I give him nebs. And check his O2. And if it drops below... 88? 90? Which one? And I call the ICU? Or you?"
- "So for the CHF patient, I check her creatinine in the morning. And if it's worse, I page you. But how much worse constitutes 'worse'? And her pressure, if it's below 90, I give a bolus. One liter. NS. But wait, should I check her weight?"

**Intern Attempting to Simplify:**
- "Let's focus on the key points. Mr. Johnson: stable COPD. Give neb at midnight. If O2 drops below 88%, call ICU."
- "Ms. Chen: CHF, watcher. Check BMP tomorrow. If pressure drops below 90, give 1 liter bolus, then call me."
- "Mr. Patel: DKA, gap closed. Check gap every 2 hours. If it reopens, call me."

**Disorganized Resident Still Confused:**
- "Okay. Neb at midnight. O2 below 88, call ICU. Got it. But wait, what about the BiPAP?"
- "BMP tomorrow. Pressure below 90, bolus, call you. Right. But what about the Lasix? Do I keep giving that?"
- "Gap every 2 hours. Call if reopens. Okay. But what number is 'reopened'? Like, above 10?"

#### 7. QUESTIONS FROM RECEIVER - 15-20 rows

**Intern Asking for Questions:**
- "What questions do you have about this patient?"
- "Is there anything unclear?"
- "Anything you want me to go over again?"

**Disorganized Resident Questions:**

*Multiple Simultaneous Questions:*
- "Yeah, I have a bunch of questions. So first, what's his oxygen requirement right now? And is he on a BMP schedule? And did you check his blood gas? And what's the attending's name? And when are we rounding tomorrow?"
- "Let me think... so, what's her baseline creatinine? And is she a code? And what floor is she on again? And did you talk to the family? And does she have any allergies?"

*Tangential Questions:*
- "What's the pathophysiology of cardiorenal syndrome again? I learned it in medical school but I forget."
- "Do you think COPD patients should be on home oxygen? Like, what's the criteria?"
- "How do you decide when someone needs ICU? Is there a scoring system?"

*Questions About Already-Covered Material:*
- "Wait, what's his diagnosis again?"
- "So is he stable or a watcher?"
- "What am I supposed to check at 2 AM?"
- "Did you say to call you or the ICU if his O2 drops?"

*Questions That Go Too Deep:*
- "What's his FEV1? Do we know his pulmonary function tests?"
- "What's her ejection fraction? Did she get an echo?"
- "What was his initial glucose? His presenting pH? His bicarbonate level?"

**Intern Answering Efficiently:**
- "He's on 2 liters nasal cannula. Dr. Smith is the attending."
- "Her baseline creatinine is 1.0. Yes, she's a full code. Room 510."
- "We can review pathophysiology later. For tonight, just focus on the plan."
- "His diagnosis is COPD exacerbation. He's stable."

**Disorganized Resident:**
- "2 liters NC. Got it. And wait, if his O2 requirement goes up, do I increase it? Or call you?"
- "Baseline 1.0. Okay, so if it's 1.2 tomorrow, that's worse, right? Do I call you?"

#### 8. MOVING TO NEXT PATIENT - 10-15 rows

**Intern Transitioning:**
- "Okay, let's move on to the next patient."
- "Next patient is Ms. Chen in room 510."
- "Got all that? Let's do patient number two."

**Disorganized Resident Transitions:**

*Not Ready to Move On:*
- "Wait, can we go back to Mr. Johnson for a second? I want to make sure I have this right."
- "Hold on, let me finish writing this down. (Long pause) Okay, what's next?"
- "Next patient? Okay. Wait, how many are there total? And which one is the sickest?"

*Confused About Organization:*
- "Ms. Chen. Is that the CHF one? Or wait, we already did the CHF one?"
- "Patient two. Got it. Wait, let me look at my list. Where is room 510 again?"
- "Next patient. Okay. Should I be writing these in order? Or by sick level?"

**Intern Maintaining Structure:**
- "Yes, we can review Mr. Johnson after I finish all the patients."
- "Yes, Ms. Chen is the CHF patient. Let me tell you about her."
- "Just write them down as I say them. We'll organize after."

#### 9. REPEATED PATTERN WITH EACH PATIENT - 15-20 rows

**Pattern Continues with Each Patient:**

*Intern Presents Patient:*
- "Ms. Chen, 82-year-old female, watcher, CHF exacerbation..."

*Resident Goes on Tangent:*
- "CHF. Okay. You know, I was reading about the new CHF guidelines. Did you know they changed the EF cutoffs for HFrEF and HFpEF?"

*Intern Redirects:*
- "That's interesting, but let me tell you what you need to do tonight."

*Resident Overthinks:*
- "Right, right. So tonight. What about her meds? Is she on a beta blocker? ACE inhibitor? What class of CHF is she? NYHA class?"

*Intern Simplifies:*
- "Those are good questions for rounds. Tonight you just need to monitor her closely."

*Resident Struggles to Focus:*
- "Monitor her. Right. But like, monitor what specifically? Everything? Her vitals? Her ins and outs?"

**Intern Getting Tired:**
- "Her blood pressure and urine output. I'll explain more. Can you let me finish?"

#### 10. FINAL PATIENT & CLOSE - 10-15 rows

**Intern on Last Patient:**
- "Last patient is Ms. Williams, she's the sickest one."
- "Final patient, then we're done."
- "One more—Ms. Williams, 55 with sepsis."

**Disorganized Resident:**
- "Last one. Okay, good. Wait, you said she's the sickest? Should we have talked about her first?"
- "Sepsis. Oh man, sepsis is complicated. There's like, SIRS criteria, qSOFA, Sepsis-3. Which one do we use here?"
- "Ms. Williams. Got it. Wait, is she unstable? Should I be doing something right now?"

**Intern Finishing:**
- "She's unstable. She's getting worse. You need to watch her closely tonight."
- "If she decompensates, call the ICU immediately."
- "Here's my number. Call me if you have any questions."

**Disorganized Resident Trying to Summarize:**
- "Okay, so to summarize... Mr. Johnson is COPD, stable, needs nebs. Ms. Chen is CHF, watcher, check her pressure. Mr. Patel is DKA... wait, we did DKA, right? And Ms. Williams is sepsis, unstable. And there was one more patient. Who was the fifth one?"
- "Got it. So if anyone gets worse, I call you. Or the ICU. Or... wait, which one do I call first?"

**Intern Final Clarification:**
- "There were only 4 patients. Mr. Johnson, Ms. Chen, Mr. Patel, Ms. Williams."
- "If someone is crashing, call the ICU. If you have questions, call me."
- "Do you feel comfortable with all of this?"

**Disorganized Resident:**
- "Oh, only 4. I thought you said 5. Okay, yeah, I think I'm good."
- "Call ICU for crashes, call you for questions. Got it. Maybe. Can you text me a summary?"
- "I think so? I mean, I have notes. I'll call if I'm confused."

### Health Literacy Level Requirements

#### INTERN STATEMENTS - CLEAR, ORGANIZED, PATIENT, INCREASINGLY SIMPLIFIED

**Rules:**
- Follow I-PASS framework systematically
- Attempt to provide organized information
- Repeatedly redirect from tangents
- Simplify when resident shows confusion
- Focus on key actionable items
- Show patience but mild frustration

**Examples:**
- "Mr. Johnson, 67-year-old male with COPD exacerbation, stable."
- "Let's focus on what you need to do tonight, not the differential diagnosis."
- "I appreciate the questions, but let me finish the handoff first."

#### RECEIVING RESIDENT RESPONSES - DISORGANIZED, TANGENTIAL, OVERTHINKING

**Rules:**
- Frequently goes on medical tangents
- Overthinks simple tasks
- Asks multiple questions simultaneously
- Loses track of key information
- Struggles with synthesis
- Gets lost in details
- Difficulty distinguishing important from unimportant
- Well-meaning but scattered

**Examples:**
- "But wait, did you rule out pneumonia? And what about PE? And..."
- "What's the pathophysiology of that again?"
- "Okay so... he needs... something? And I check... wait, what do I check?"
- "That's interesting. I was reading about that. Did you know that..."

### CSV Format Specification

```csv
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,tangentiality_level
Opening,1,"Ready for handoff? I've got 5 patients for you.","Yeah, okay. Wait, let me find my patient list. Where did I put it? Hold on.",Resident shows poor organization from start; lacks preparation for handoff,Medium
Illness_Severity,1,"Mr. Johnson is stable.","Stable. Okay, so what does stable mean exactly? Like, his vitals are okay?",Resident seeks unnecessary clarification on basic term; shows poor clinical judgment,Medium
Patient_Summary,1,"67-year-old male with COPD exacerbation.","COPD exacerbation. Okay. But wait, did you rule out pneumonia? Because COPD and pneumonia can look really similar.",Resident immediately goes into differential diagnosis tangent; loses focus on handoff purpose,High
Action_List,1,"He needs another breathing treatment at midnight.","Breathing treatment at midnight. Okay. But wait, what nebulizer medication? Albuterol? And what if he doesn't respond?",Resident overthinks simple task; shows anxiety about decision-making; focuses on unlikely scenarios,High
Situation_Awareness,1,"If his O2 drops below 88%, call the ICU.","Call ICU if O2 below 88%. Makes sense. But you know, I've been wondering about the threshold for ICU transfer. Is 88% the right number?",Resident goes on medical tangent during critical safety information; questions evidence-based threshold,High
Synthesis,1,"Can you summarize what I just told you about this patient?","Okay, so... Mr. Johnson has COPD. And he needs... breathing treatments? And I check... something. Labs? And if he gets worse, I... call someone?",Resident demonstrates poor synthesis; missing key details; disorganized recall,High
Questions,1,"What questions do you have?","Yeah, I have a bunch of questions. So first, what's his oxygen requirement right now? And is he on a BMP schedule? And did you check his blood gas?",Resident asks multiple questions simultaneously; mixes important and unimportant; poor prioritization,High
Intern_Redirect,1,"Let's focus on what you need to do tonight, not the differential diagnosis.","Right, right. So tonight. What about his meds? Is he on a beta blocker? ACE inhibitor?",Intern appropriately redirects; resident immediately diverts again; shows difficulty maintaining focus,High
```

## Step-by-Step Workflow

### Step 1: Patient Case Analysis
```
Input: User provides patient case for handoff
Action: Parse and extract:
- Diagnosis and illness severity
- Key events and hospital course
- Specific action items
- Potential overnight complications
- Contingency plans
```

### Step 2: Generate Opening (8-12 rows)
```
Intern initiates handoff professionally
Resident shows disorganization (looking for list, etc.)
Resident asks clarifying questions about structure
```

### Step 3: Generate Illness Severity (10-15 rows)
```
Intern states severity clearly
Resident overthinks definition
Resident goes on tangent about stability criteria
Intern redirects
```

### Step 4: Generate Patient Summary (30-40 rows)
```
Intern provides organized one-liner, events, course
Resident goes on differential diagnosis tangents
Resident overthinks presentation
Resident asks about pathophysiology
Intern repeatedly redirects to overnight plan
```

### Step 5: Generate Action List (25-35 rows)
```
Intern gives specific actionable tasks
Resident overthinks each task
Resident gets lost in protocol details
Resident asks "what if" questions
Intern simplifies to key points
```

### Step 6: Generate Situation Awareness (20-30 rows)
```
Intern explains contingencies
Resident goes on medical knowledge tangents
Resident overthinks criteria and thresholds
Resident misses forest for trees
Intern provides simplified if-then statements
```

### Step 7: Generate Synthesis (15-25 rows)
```
Intern requests read-back
Resident provides scattered/incomplete summary
Resident demonstrates poor organization of information
Intern helps organize key points
Resident still shows confusion
```

### Step 8: Generate Questions (15-20 rows)
```
Resident asks multiple questions simultaneously
Resident asks tangential questions
Resident asks about already-covered material
Resident asks overly detailed questions
Intern answers efficiently and redirects
```

### Step 9: Generate Transitions (10-15 rows)
```
Moving between patients
Resident not ready to move on
Resident confused about organization
Intern maintains structure
Pattern repeats
```

### Step 10: Generate Final Patient & Close (10-15 rows)
```
Intern completes last patient
Resident still tangential and confused
Intern attempts final synthesis
Resident shows poor recall of all patients
Intern offers support and provides number
```

### Step 11: Compile and Format CSV
```
Combine all sections
Ensure minimum 100 rows
Verify realistic tangential patterns
Show difficulty with synthesis throughout
Add communication teaching notes
Assign tangentiality levels
Output clean CSV format
```

## Output Format

Always output as downloadable CSV file with UTF-8 encoding.

**Required Columns:**
1. `interaction_type`: Category (Opening, Illness_Severity, Patient_Summary, Action_List, etc.)
2. `statement_variant`: Number indicating which variation (1, 2, 3...)
3. `intern_statement`: What the intern says
4. `receiving_resident_response`: How the disorganized resident responds
5. `communication_notes`: Teaching points, communication challenges, cognitive issues
6. `tangentiality_level`: Low, Medium, High (indicating degree of tangential thinking)

## Quality Checks

Before outputting, verify:
- ✓ Minimum 100 rows generated
- ✓ All I-PASS elements covered
- ✓ Realistic tangential thinking patterns
- ✓ Resident overthinks and gets lost in details
- ✓ Resident struggles with synthesis
- ✓ Intern shows patience and simplification
- ✓ Differential diagnosis rabbit holes demonstrated
- ✓ Difficulty distinguishing important from unimportant shown
- ✓ CSV is properly formatted

## Success Criteria

A successful output will:
✓ Have 100+ realistic handoff conversation turns
✓ Follow I-PASS framework despite tangents
✓ Show realistic disorganized/tangential resident behavior
✓ Demonstrate intern patience and teaching
✓ Highlight cognitive overload and synthesis difficulty
✓ Show appropriate intern simplification strategies
✓ Include teaching moments about focus and organization
✓ Create usable CSV format for training purposes
✓ Demonstrate realistic learning needs of overwhelmed residents

## Usage Notes

- This skill works for any patient case
- Adjust complexity based on number of patients
- Can generate multiple patient handoffs in sequence
- CSV output is immediately usable for:
  - Communication skills training
  - IPASS handoff simulation
  - Clinical reasoning organization training
  - Teaching skills for interns
  - Cognitive load management education
  - Focus and prioritization training
