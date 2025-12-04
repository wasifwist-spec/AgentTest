# IPASS Handoff: Distracted Resident Database Generator

## Overview
Generate comprehensive IPASS handoff conversation question-answer pairs where the RECEIVING resident is DISTRACTED and frequently goes OFF-TOPIC. Creates extensive CSV databases with 100+ rows per patient handoff covering the complete I-PASS framework with realistic interruptions, topic diversions, and redirection attempts by the intern giving the handoff.

## When to Use This Skill
- User provides a patient case for IPASS handoff training
- User requests "make IPASS handoff with distracted resident", "generate handoff interruption scenario"
- User mentions creating training data for communication challenges, handoff safety, or handling difficult team dynamics
- User wants realistic intern-resident interaction with attention barriers

## Core Functionality

### Input Processing
When user provides a patient case:
1. Parse the clinical scenario (diagnosis, active issues, pending tasks, contingency plans)
2. Identify key handoff elements per I-PASS framework
3. Determine appropriate off-topic distractions (personal stories, unrelated medical topics, phone interruptions, side conversations)
4. Map out realistic redirection attempts and communication challenges

### I-PASS Framework
**I** - Illness severity (stable, watcher, unstable)
**P** - Patient summary (one-liner, events leading to admission, hospital course, ongoing assessment)
**A** - Action list (To-Do items, timeline)
**S** - Situation awareness and contingency planning (what might happen, what to do if it does)
**S** - Synthesis by receiver (read-back, questions)

### Output Structure
Generate CSV with these column headers:
```
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,distraction_level
```

### Interaction Types to Generate (100+ rows minimum)

#### 1. HANDOFF OPENING - 8-12 rows

**Intern Initiating Handoff:**
- "Hey, I'm signing out my patients to you. You ready?"
- "I've got 5 patients to hand off. Do you have a minute?"
- "Let me give you sign-out for the team. You good to go?"
- "Ready for handoff? I've got the patient list pulled up."

**Distracted Resident - Initial Responses:**
- "Yeah, sure, just one sec. (Texting on phone) Okay, go ahead."
- "Hold on. (To another resident) Did you see that game last night? Crazy finish. (Back to intern) Yeah, sorry, go ahead."
- "Uh huh. Wait, before you start, did you hear about the new attending starting next month? I heard she's really tough."
- "(Looking at phone) Yeah, I'm listening. Start."
- "Okay. Oh wait, have you eaten? I'm starving. The cafeteria closes in 20 minutes."

**Intern Redirecting:**
- "Okay... so first patient is Mr. Johnson in room 403."
- "Let me just run through these quickly so you have all the info."
- "This shouldn't take long. First patient..."

#### 2. I - ILLNESS SEVERITY - 10-15 rows

**Intern Stating Severity:**
- "Mr. Johnson, 67-year-old male, he's stable."
- "This is a watcher - Ms. Chen in 510, could go either way tonight."
- "Room 312, unstable, likely heading to ICU."
- "This patient is pretty stable, shouldn't need much overnight."

**Distracted Resident Responses:**

*Minimal Distraction:*
- "Okay, stable. Got it."
- "Watcher. What room again?"
- "Unstable. (Looking at phone) Sorry, continue."

*Moderate Distraction:*
- "Stable. Cool. Hey, speaking of stable, did you see that patient in the ED? The one with the weird rash?"
- "Watcher. Got it. Oh man, I had a watcher last night that turned into a total disaster. Coded at 3 AM. Do you know how to run a code?"
- "(Phone rings) Sorry, I gotta take this real quick. (Answers phone) Hello? Yeah. Uh huh. Okay. (Hangs up) Sorry, what were you saying?"

*High Distraction:*
- "Yeah, uh huh. (Completely looking away at computer) Oh wow, my lab results are finally back from my physical. My cholesterol is high. Do you think I should start a statin?"
- "Stable, got it. That reminds me, I need to talk to you about something. My evaluation from last rotation was terrible. Can you believe the attending said I needed to work on my communication skills? Me!"
- "(Another resident walks by) Hey! Did you finish your notes yet? I'm still waiting on that consult to call back. (Back to intern) Sorry, you were saying something about someone being stable?"

**Intern Redirecting/Persisting:**
- "Yeah, we can talk about that later. So Mr. Johnson is stable..."
- "Let's focus on the patients first. Mr. Johnson, stable, 67-year-old..."
- "I really need to finish this handoff. Mr. Johnson, room 403, stable..."

#### 3. P - PATIENT SUMMARY - 30-40 rows

**Intern Giving Summary:**

*One-liner:*
- "67-year-old male with COPD exacerbation."
- "82-year-old female with CHF exacerbation and acute kidney injury."
- "45-year-old with diabetic ketoacidosis."

*Events Leading to Admission:*
- "He came in yesterday with shortness of breath and wheezing."
- "She came in through the ED this morning with leg swelling and shortness of breath."
- "Came in with nausea, vomiting, blood sugar over 500."

*Hospital Course:*
- "We started him on steroids and nebulizers. He's been improving steadily."
- "We've been diuresing her. She's down 2 liters since admission."
- "We've been running the DKA protocol. His gap closed this afternoon and we transitioned him to subQ insulin."

**Distracted Resident Responses:**

*During One-liner:*
- "COPD. Okay. Oh man, COPD reminds me of this patient I had last month who also had COPD but turned out to have lung cancer too. It was wild. They found it on a CT. Have you ever seen a primary lung cancer on imaging?"
- "CHF and AKI. Got it. Wait, what's the dose of Lasix we use for CHF exacerbations again? I always forget."
- "DKA. (Yawning) Sorry, I'm so tired. I was up until 2 AM studying for boards. Did you start studying yet?"

*During Events Leading to Admission:*
- "Shortness of breath and wheezing, okay. (Phone buzzes) Hold on. (Reads text) Ugh, my roommate is so annoying. (Back to intern) What were you saying?"
- "Leg swelling... wait, did you check a d-dimer? Could be a PE. Did you think about PE?"
- "(Interrupting) Nausea and vomiting, blood sugar 500. Classic. You know what's crazy? I saw a DKA patient last week with a glucose of 900. Nine hundred! Can you imagine? The attending said it was the highest he'd ever seen."

*During Hospital Course:*
- "Steroids and nebs, improving. Good. Hey, random question - are you going to that lecture tomorrow on sepsis? I heard it's supposed to be good."
- "Diuresing, down 2 liters. Nice. (Looking at own patient list) Oh crap, I forgot to put in a Lasix order for my patient. Can I do that real quick?"
- "(Interrupting) Wait, you said the gap closed? What was the gap? Actually, never mind, I'm sure it's fine. Continue."

**Intern Redirecting:**
- "Can we finish this handoff first? So his gap closed and we transitioned..."
- "I really need to get through all the patients. So he's on subQ insulin now..."
- "Let's stay focused. The important thing is he's been improving..."
- "Yeah, we can talk about that after. Right now, the key point is..."

#### 4. A - ACTION LIST (To-Do Items) - 25-35 rows

**Intern Giving Action Items:**

*Specific Tasks:*
- "Overnight, he needs another breathing treatment at midnight."
- "She needs a repeat BMP in the morning to check her creatinine."
- "He needs his gap checked every 2 hours until it normalizes."
- "Recheck blood sugar at 2 AM."
- "Continue IV fluids at 150 per hour."
- "She's NPO for a procedure in the morning."

*Timeline Specifications:*
- "The BMP should be drawn at 6 AM."
- "If his oxygen drops below 90%, increase his O2."
- "Call me if her urine output is less than 30 cc's an hour."
- "Repeat chest X-ray in the morning before rounds."

**Distracted Resident Responses:**

*Low Engagement:*
- "Breathing treatment at midnight. Got it. (Clearly not writing it down)"
- "Repeat BMP. Okay. (Looking at phone) Uh huh."
- "Check gap every 2 hours. (Yawning) Okay."

*Off-Topic During Critical Tasks:*
- "Gap every 2 hours. That's a lot. Hey, do you know if the lab is fast at night? Last night they took forever to result my cultures."
- "(Interrupting) Wait, you said NPO? That reminds me, I haven't eaten dinner. Do you think I'll have time to grab food tonight?"
- "Repeat BMP at 6 AM. Got it. Speaking of morning labs, do you ever wonder why we draw labs so early? Patients hate it. I read this article about how sleep deprivation in hospitals is bad for recovery."

*Missing Critical Information:*
- "Okay, check something at 2 AM. What was it again?"
- "Wait, what did you say about the oxygen? I was reading this text."
- "(Distracted by another resident walking by) Hey, did you finish your admission note? (Back to intern) Sorry, what was the task?"

*Tangential Medical Discussions:*
- "Call if urine output is low. Good. You know what's interesting about urine output? I read that in sepsis, urine output isn't actually a great marker of kidney perfusion. They're moving away from using it in the new sepsis guidelines."
- "IV fluids at 150 per hour. Okay. Hey, what fluids do you use? I always use NS but someone told me LR is better. What do you think?"

**Intern Redirecting/Emphasizing:**
- "This is important - he needs his gap checked every 2 hours. Did you get that?"
- "Are you writing this down? It's critical that you check his blood sugar at 2 AM."
- "Hey, I need you to focus for a sec. If her O2 drops below 90%, you need to increase it. Okay?"
- "Can you read that back to me? I want to make sure you have it."

#### 5. S - SITUATION AWARENESS & CONTINGENCY PLANNING - 20-30 rows

**Intern Explaining What Might Happen:**

*Potential Complications:*
- "He could get worse overnight. If his work of breathing increases, he might need BiPAP."
- "Watch out for her blood pressure. She's been a little hypotensive. If it drops below 90 systolic, give a bolus."
- "His potassium has been trending down. If it drops below 3.5, he'll need repletion."
- "She's at risk for arrhythmias. If she develops a-fib, call cardiology."

*If-Then Scenarios:*
- "If his O2 sat drops below 88%, call the ICU."
- "If she develops chest pain, get an EKG and call me."
- "If his blood sugar goes over 300, give 4 units of sliding scale insulin."
- "If she spikes a fever, get blood cultures and start antibiotics."

**Distracted Resident Responses:**

*Dismissive:*
- "Yeah, yeah, BiPAP. He'll be fine."
- "Hypotensive, give a bolus. I know how to manage pressure."
- "(Not really listening) Uh huh, call cardiology. Got it."

*Over-Confident/Tangential:*
- "A-fib? Interesting. I actually just read about the new a-fib guidelines. Did you know they changed the anticoagulation criteria? CHA2DS2-VASc score is..."
- "(Interrupting) If O2 drops, call ICU. Yeah, I know. I had to call the ICU last night for a patient. The attending was so annoyed. He made me feel like an idiot. Do you think I called too early?"
- "Sliding scale insulin. Got it. Hey, speaking of diabetes, my dad just got diagnosed with diabetes. Should he see an endocrinologist or is his primary care doc enough?"

*Completely Off-Topic:*
- "Chest pain, EKG. Okay. (Phone rings) Sorry, I really need to take this. (Steps away to talk)"
- "Blood cultures and antibiotics. Sure. Oh man, that reminds me, I need to get my flu shot. Have you gotten yours yet? Do you think we really need it?"
- "(Another resident interrupts) Hey, are you going to that party on Saturday? (Back to intern) Sorry, what were you saying about fever?"

*Missing Critical Safety Information:*
- "Wait, what do I do if his oxygen drops? Sorry, I spaced out."
- "If what happens I call you? Can you say that again?"
- "(Checking phone) Hmm? Oh, yeah, I got it. (Clearly didn't hear it)"

**Intern Re-emphasizing:**
- "This is really important. If his O2 drops below 88%, you need to call the ICU immediately. Can you repeat that back?"
- "Did you hear me? If she develops chest pain, get an EKG and call me right away."
- "I need you to listen to this part. If he spikes a fever, you need to get cultures before giving antibiotics. Okay?"
- "This is the most important thing - if her pressure drops below 90 systolic, give a liter bolus. Do you have that written down?"

#### 6. S - SYNTHESIS BY RECEIVER (Read-back) - 15-25 rows

**Intern Requesting Read-back:**
- "Can you summarize back what I just told you?"
- "What are you going to do overnight for this patient?"
- "Tell me the key action items."
- "What's your plan if he decompensates?"

**Distracted Resident Inadequate Synthesis:**

*Minimal/Incomplete:*
- "Uh, he's got COPD, he's stable, check some labs."
- "She needs Lasix. And... some other stuff."
- "He's a diabetic. Check his sugar."
- "Monitor him. Call if anything changes."

*Confused/Inaccurate:*
- "So... he needs BiPAP now?"
- "Wait, is this the CHF patient or the COPD patient?"
- "She needs... antibiotics? Or was that a different patient?"
- "I call you if his pressure is high? Or low? I forget."

*Distracted During Synthesis:*
- "He's stable with COPD and... (phone buzzes) sorry, hold on... and he needs something checked."
- "So the plan is... wait, who are we talking about again? The guy in 403?"
- "(Looking at own phone) Uh, yeah, I got it. He's the CHF guy, check labs, call if issues."

*Off-Topic During Synthesis:*
- "Okay so COPD exacerbation on steroids and... hey, do you use oral or IV steroids for COPD? I read that oral is just as good."
- "DKA patient, gap closed, on subQ insulin... speaking of insulin, did you know that insulin was discovered in Canada? I learned that on a podcast."
- "She's at risk for arrhythmias... you know what's weird? I've never actually seen someone cardioverted. Have you?"

**Intern Correcting/Re-teaching:**
- "No, not BiPAP now. I said if his work of breathing gets worse, he might need it."
- "This is Mr. Johnson, the COPD patient. Let me go over it again."
- "No, not antibiotics. Blood cultures if he spikes a fever, then antibiotics."
- "Low. If her blood pressure goes below 90 systolic, you give a bolus."
- "Can you put your phone down and focus? This is important patient safety information."

#### 7. QUESTIONS FROM RECEIVER - 15-20 rows

**Intern Asking if There Are Questions:**
- "Any questions about this patient?"
- "Does that all make sense?"
- "Is there anything unclear?"
- "What questions do you have?"

**Distracted Resident Questions:**

*Off-Topic Questions:*
- "Yeah, I have a question. What time does the cafeteria close again?"
- "Do you know when we get our next schedule? I'm trying to plan a trip."
- "Random question - do you know if I can use my CME funds for board review courses?"
- "Not about the patient, but did you finish your procedure log? Mine's due tomorrow."

*Vague/Unfocused Questions:*
- "Um, what was his name again?"
- "What room is he in?"
- "Wait, how many patients are you signing out?"
- "Is this the guy with the breathing thing?"

*Questions About Previously Covered Material:*
- "What's his diagnosis again?"
- "When do I need to check his labs? You said that already, right?"
- "If something happens, do I call you or the attending?"
- "What was I supposed to do at 2 AM? I forgot to write it down."

*Completely Random Questions:*
- "Hey, have you rotated at the VA yet? How is it?"
- "Do you think I should do a fellowship?"
- "Did you go to medical school here or somewhere else?"

**Intern Responses:**
- "Questions about the patient?"
- "Let's focus on the handoff. Questions about Mr. Johnson?"
- "Can we finish the signout first, then we can talk about other stuff?"
- "I just told you that. His diagnosis is COPD exacerbation."

#### 8. MOVING TO NEXT PATIENT - 10-15 rows

**Intern Transitioning:**
- "Okay, next patient is Ms. Chen in room 510."
- "Let me move on to the second patient."
- "Got it? Next patient is..."
- "Alright, patient number two."

**Distracted Resident Transitions:**

*Delayed Transition:*
- "Wait, go back to the first patient for a sec. What was his name?"
- "Hold on, let me finish writing this down. (Takes 2 minutes) Okay, go ahead."
- "(Phone rings) Sorry, I really need to take this. Give me a minute."

*Off-Topic Comments:*
- "Next patient? Okay. Man, I'm so tired. How many more do you have?"
- "Room 510. Got it. Hey, is that the room with the broken TV? I had a patient complain about that yesterday."
- "Second patient. Cool. By the way, did you see that email about the new parking situation? So annoying."

*Poor Organization:*
- "Wait, let me find my patient list. Where did I put it? (Searching) Okay, I'm ready."
- "Which patient list are we using? The one from the computer or the printed one?"
- "(Writing on wrong patient) Oh wait, this is a different patient. Let me start a new page."

**Intern Redirecting:**
- "We can go back to him later. Let me finish the other patients first."
- "I need to get through all of these. Next patient..."
- "Can you focus? I have 3 more patients to sign out."

#### 9. REPEATED DISTRACTIONS THROUGHOUT - 10-15 rows

**Ongoing Distraction Patterns:**

*Phone Interruptions:*
- "(Phone buzzes repeatedly) Sorry, my girlfriend keeps texting me. She's mad I'm staying late."
- "(Scrolling through phone) Oh wow, did you see this news story? Crazy."
- "Hold on, I need to order dinner before the restaurant closes. (Opens food app) Keep going, I'm listening."

*Environmental Distractions:*
- "(Looking out window) Is it raining? I hope I didn't leave my car windows open."
- "(Another resident walks by) Hey! We still on for drinks Friday?"
- "(Alarm goes off) Oh, I need to take my medication. One sec. (Leaves to get water)"

*Stream of Consciousness:*
- "You know what we should do? We should have a better handoff system. I read about this hospital that uses a checklist. Do you think that would help?"
- "I wonder if we're the only team still here. What time is it anyway?"
- "My feet hurt so much. These shoes are terrible. Do you have good shoe recommendations?"

**Intern Frustration/Redirection:**
- "Can you please focus? This is important."
- "I really need you to pay attention. These are sick patients."
- "Can we please finish this? I need to go home."
- "You're going to be taking care of these patients tonight. You need to know this information."

#### 10. FINAL PATIENT SUMMARY & CLOSE - 5-10 rows

**Intern Completing Handoff:**
- "Okay, that's all 5 patients. Any final questions?"
- "So to summarize, you've got Mr. Johnson, Ms. Chen, Mr. Patel, Mrs. Rodriguez, and Ms. Williams."
- "Here's my number if you need anything overnight."
- "Is there anything you want me to go over again?"

**Distracted Resident Closing:**
- "Yeah, I think I got it. Probably. Maybe text me a summary?"
- "Okay, cool. Hey, before you go, can you help me with my patient's insulin dosing?"
- "Got it. Thanks. (Immediately looks at phone) Oh man, I missed like 10 texts."
- "(Already walking away) Yeah, thanks, I'll call if I need you."
- "Wait, can you send me that patient list? I didn't write down all the room numbers."

**Intern Final Attempts:**
- "Are you sure? These are your patients now."
- "Do you want me to write this down for you?"
- "Can you at least tell me the illness severity for each patient?"
- "Please call me if you have any questions. Patient safety is important."

### Health Literacy Level Requirements

#### INTERN STATEMENTS - CLEAR, ORGANIZED, I-PASS STRUCTURED

**Rules:**
- Follow I-PASS framework systematically
- Use clear, concise medical language
- Provide specific details and actionable items
- Professional and direct
- Shows frustration appropriately when repeatedly interrupted
- Attempts to redirect and refocus

**Examples:**
- "Mr. Johnson, 67-year-old male with COPD exacerbation, stable. He came in yesterday with shortness of breath."
- "This is important - if his O2 drops below 88%, you need to call the ICU."
- "Can you please focus? I need to finish this handoff."

#### RECEIVING RESIDENT RESPONSES - DISTRACTED, OFF-TOPIC, SCATTERED

**Rules:**
- Frequently goes off-topic
- Shows poor attention/focus
- Asks irrelevant questions
- Misses important information
- Phone distractions
- Personal stories and tangents
- Inconsistent engagement
- May be friendly but unprofessional

**Examples:**
- "COPD, got it. Hey, did you see that game last night?"
- "Wait, what did you say? I was reading this text."
- "That reminds me of this patient I had last month..."
- "(Phone buzzes) Hold on, I need to check this."

### CSV Format Specification

```csv
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,distraction_level
Opening,1,"Hey, I'm signing out my patients to you. You ready?","Yeah, sure, just one sec. (Texting on phone) Okay, go ahead.",Resident showing immediate inattention; multitasking during patient safety handoff,Medium
Illness_Severity,1,"Mr. Johnson, 67-year-old male, he's stable.","Stable. Cool. Hey, speaking of stable, did you see that patient in the ED? The one with the weird rash?",Resident diverts to unrelated patient; fails to focus on current handoff,High
Patient_Summary,1,"He came in yesterday with shortness of breath and wheezing.","Shortness of breath and wheezing, okay. (Phone buzzes) Hold on. (Reads text) Ugh, my roommate is so annoying. (Back to intern) What were you saying?",Phone interruption during critical clinical information; resident loses thread of conversation,High
Action_List,1,"Overnight, he needs another breathing treatment at midnight.","Breathing treatment at midnight. Got it. (Clearly not writing it down)",Resident verbally acknowledges but shows no documentation behavior; high risk for missed task,Medium
Situation_Awareness,1,"He could get worse overnight. If his work of breathing increases, he might need BiPAP.","Yeah, yeah, BiPAP. He'll be fine.",Dismissive response; overconfident without engaging with contingency planning,Medium
Intern_Redirect,1,"This is important - if his O2 drops below 88%, you need to call the ICU immediately. Can you repeat that back?","Wait, what do I do if his oxygen drops? Sorry, I spaced out.",Resident admits inattention; missed critical safety parameter; intern appropriately requests read-back,High
Synthesis,1,"Can you summarize back what I just told you?","Uh, he's got COPD, he's stable, check some labs.",Inadequate synthesis; missing action items and contingency plans; demonstrates poor information retention,High
Questions,1,"Any questions about this patient?","Yeah, I have a question. What time does the cafeteria close again?",Completely off-topic question; shows misplaced priorities; unprofessional during patient handoff,High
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
Resident shows early signs of distraction
Resident may be on phone, tired, or preoccupied
```

### Step 3: Generate Illness Severity (10-15 rows)
```
Intern states stable/watcher/unstable
Resident responds with minimal engagement OR
Resident goes off on tangent about related topic
Include various levels of distraction
```

### Step 4: Generate Patient Summary (30-40 rows)
```
Intern provides one-liner, admission events, hospital course
Resident interrupts with:
  - Personal stories
  - Unrelated questions
  - Phone distractions
  - Tangential medical discussions
Intern attempts to redirect
```

### Step 5: Generate Action List (25-35 rows)
```
Intern gives specific tasks and timelines
Resident shows:
  - Poor documentation
  - Missing information while distracted
  - Off-topic responses during critical tasks
Intern emphasizes and re-states important items
```

### Step 6: Generate Situation Awareness (20-30 rows)
```
Intern explains what might happen and if-then scenarios
Resident:
  - Dismisses concerns
  - Gets distracted during critical safety information
  - Goes on tangents about guidelines/personal experiences
Intern re-emphasizes patient safety
```

### Step 7: Generate Synthesis (15-25 rows)
```
Intern requests read-back
Resident provides:
  - Incomplete summary
  - Inaccurate information
  - Distracted/confused synthesis
Intern corrects and re-teaches
```

### Step 8: Generate Questions (15-20 rows)
```
Resident asks off-topic or irrelevant questions
Asks about previously covered material
Random personal questions
Intern redirects to patient-focused questions
```

### Step 9: Generate Transitions (10-15 rows)
```
Moving between patients with continued distractions
Poor organization from resident
Intern attempts to maintain efficiency
```

### Step 10: Generate Ongoing Distractions (10-15 rows)
```
Phone interruptions throughout
Environmental distractions
Stream of consciousness comments
Intern shows appropriate frustration
```

### Step 11: Generate Closing (5-10 rows)
```
Intern completes handoff
Resident shows continued poor engagement
Intern makes final safety appeals
```

### Step 12: Compile and Format CSV
```
Combine all sections
Ensure minimum 100 rows
Verify realistic distraction patterns
Add communication teaching notes
Assign distraction levels
Output clean CSV format
```

## Output Format

Always output as downloadable CSV file with UTF-8 encoding.

**Required Columns:**
1. `interaction_type`: Category (Opening, Illness_Severity, Patient_Summary, Action_List, etc.)
2. `statement_variant`: Number indicating which variation (1, 2, 3...)
3. `intern_statement`: What the intern says
4. `receiving_resident_response`: How the distracted resident responds
5. `communication_notes`: Teaching points, communication failures, safety concerns
6. `distraction_level`: Low, Medium, High (indicating severity of distraction)

## Quality Checks

Before outputting, verify:
- ✓ Minimum 100 rows generated
- ✓ All I-PASS elements covered
- ✓ Realistic distraction patterns throughout
- ✓ Multiple types of distractions (phone, personal, tangential)
- ✓ Intern shows appropriate redirection attempts
- ✓ Intern shows escalating frustration
- ✓ Critical patient safety information is emphasized
- ✓ Resident synthesis is inadequate/incomplete
- ✓ CSV is properly formatted

## Success Criteria

A successful output will:
✓ Have 100+ realistic handoff conversation turns
✓ Follow I-PASS framework systematically
✓ Include diverse distraction types (phone, personal stories, tangents)
✓ Show escalating communication challenges
✓ Demonstrate intern professionalism and persistence
✓ Highlight patient safety risks from poor attention
✓ Include appropriate teaching moments
✓ Create usable CSV format for training purposes
✓ Demonstrate realistic team dynamics challenges

## Usage Notes

- This skill works for any patient case
- Adjust severity based on patient complexity
- Can generate multiple patient handoffs in sequence
- CSV output is immediately usable for:
  - Communication skills training
  - IPASS handoff simulation
  - Patient safety education
  - Team dynamics training
  - Professionalism education
