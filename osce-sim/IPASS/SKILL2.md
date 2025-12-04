# IPASS Handoff: Curt & Interrupting Resident Database Generator

## Overview
Generate comprehensive IPASS handoff conversation question-answer pairs where the RECEIVING resident is CURT, IMPATIENT, and CUTS OFF the intern before they can finish. Creates extensive CSV databases with 100+ rows per patient handoff covering the complete I-PASS framework with realistic interruptions, dismissive responses, and the intern's struggle to convey critical information.

## When to Use This Skill
- User provides a patient case for IPASS handoff training
- User requests "make IPASS handoff with impatient resident", "generate handoff with interruptions"
- User mentions creating training data for handling difficult team dynamics, assertiveness training, or communication under pressure
- User wants realistic intern-resident interaction with authority gradients and time pressure

## Core Functionality

### Input Processing
When user provides a patient case:
1. Parse the clinical scenario (diagnosis, active issues, pending tasks, contingency plans)
2. Identify key handoff elements per I-PASS framework
3. Determine points where resident would cut off or dismiss information
4. Map out realistic intern persistence attempts and escalation

### I-PASS Framework
**I** - Illness severity (stable, watcher, unstable)
**P** - Patient summary (one-liner, events leading to admission, hospital course, ongoing assessment)
**A** - Action list (To-Do items, timeline)
**S** - Situation awareness and contingency planning (what might happen, what to do if it does)
**S** - Synthesis by receiver (read-back, questions)

### Output Structure
Generate CSV with these column headers:
```
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,interruption_severity
```

### Interaction Types to Generate (100+ rows minimum)

#### 1. HANDOFF OPENING - 8-12 rows

**Intern Initiating Handoff:**
- "Hey, I need to give you sign-out for my patients."
- "Ready for handoff? I've got 5 patients."
- "Let me go over the patient list with you."
- "I'm signing out to you. Do you have a minute?"

**Curt Resident - Initial Responses:**
- "Make it quick. I'm busy."
- "Yeah, I don't have a lot of time. Go."
- "How many patients? Let's just do the sick ones."
- "Just send me the list. I'll read it."
- "(Looking at watch) I've got 5 minutes. Start."
- "I already saw the patient list. Just tell me what's important."

**Intern Attempting Professional Handoff:**
- "Okay, I'll go through them quickly. First patient is—"
- "I really need to make sure you have all the information. First—"
- "This shouldn't take long, but there are some important details—"

**Curt Resident Cutting Off:**
- "(Interrupting) Just get to the point."
- "(Interrupting) I said I'm busy. Skip to the sick ones."
- "(Interrupting) I don't need the whole story. What do I need to do?"

#### 2. I - ILLNESS SEVERITY - 10-15 rows

**Intern Stating Severity:**
- "Mr. Johnson, 67-year-old male, he's stable—"
- "Ms. Chen in 510 is a watcher, she could—"
- "Room 312 is unstable, likely going to the ICU—"
- "This patient is pretty stable, but I want to make sure—"

**Curt Resident Responses:**

*Minimal Acknowledgment:*
- "(Interrupting) Stable. Next."
- "Watcher. Got it. Move on."
- "(Interrupting) Unstable, ICU. What else?"

*Dismissive:*
- "If he's stable, why are you even telling me about him?"
- "(Interrupting) Watcher? They're all watchers. What's the actual problem?"
- "Yeah, yeah, unstable. I can see that from the vital signs. Next patient."

*Impatient:*
- "(Interrupting) I don't need the age and room number. Just tell me what's wrong."
- "Can you go faster? I have other things to do."
- "(Interrupting) Stable means I don't need to worry about him. Skip him."

**Intern Attempting to Continue:**
- "But I need to tell you about—"
- "Wait, there's important information about—"
- "Can I just finish? He's stable but—"

**Curt Resident Cutting Off:**
- "(Interrupting) But what? Either he's stable or he's not."
- "(Interrupting) No. Next patient."
- "(Interrupting) I'll read the chart if I need details. Next."

#### 3. P - PATIENT SUMMARY - 30-40 rows

**Intern Giving Summary:**

*One-liner:*
- "67-year-old male with COPD exacerbation—"
- "82-year-old female with CHF and acute kidney—"
- "45-year-old with diabetic ketoacidosis—"

*Events Leading to Admission:*
- "He came in yesterday with shortness of breath—"
- "She presented to the ED this morning with—"
- "He was found unresponsive at home and—"

*Hospital Course:*
- "We started him on steroids and nebs, he's been improving—"
- "We've been diuresing her and she's down 2 liters—"
- "We ran the DKA protocol, his gap closed this afternoon—"

**Curt Resident Interruptions:**

*During One-liner:*
- "(Interrupting) COPD exacerbation. I know what COPD is. What do you need me to do?"
- "(Interrupting) CHF and AKI. Classic. Move on."
- "(Interrupting) DKA. Got it. What's the gap?"
- "(Interrupting) Yeah, yeah, I read the admission note. Skip to what's happening now."

*During Events Leading to Admission:*
- "(Interrupting) I don't need the whole history. What happened today?"
- "(Interrupting) That's all in the chart. Tell me what changed."
- "(Interrupting) Found unresponsive. Okay. And?"
- "(Interrupting) I don't care how he got here. What's the current issue?"

*During Hospital Course:*
- "(Interrupting) Steroids and nebs. Standard. What else?"
- "(Interrupting) Down 2 liters. Good. Is she stable now or not?"
- "(Interrupting) Gap closed. Great. So he's done with the DKA protocol?"
- "(Interrupting) I don't need every detail. Just tell me if there are any active issues."

**Intern Attempting to Finish:**
- "But I need to tell you that he's still on—"
- "Wait, the important part is that she—"
- "If you let me finish, I was going to say—"
- "This is important—he still needs—"

**Curt Resident Shutting Down:**
- "(Interrupting) Does he need something overnight? Yes or no."
- "(Interrupting) Is she stable? That's all I need to know."
- "(Interrupting) No. I'm sure it's in the chart. Next patient."
- "(Interrupting) You're taking too long. Get to the point."

#### 4. A - ACTION LIST (To-Do Items) - 25-35 rows

**Intern Giving Action Items:**

*Specific Tasks:*
- "He needs another breathing treatment at midnight—"
- "She needs a repeat BMP in the morning to check—"
- "You need to check his anion gap every 2 hours—"
- "His blood sugar needs to be checked at 2 AM—"
- "Continue IV fluids at 150 per hour—"
- "She's NPO for a procedure in the morning, so don't—"

*Timeline Specifications:*
- "The BMP should be drawn at 6 AM before—"
- "If his oxygen drops below 90%, you need to—"
- "Call me if her urine output is less than 30 cc's—"
- "Repeat chest X-ray in the morning before rounds—"

**Curt Resident Interruptions:**

*Dismissive of Tasks:*
- "(Interrupting) Breathing treatment at midnight. I know. It's in the orders."
- "(Interrupting) Repeat BMP. Obviously. Next."
- "(Interrupting) Check gap every 2 hours. That's the protocol. What else?"
- "(Interrupting) I can read the orders. Tell me what's NOT in the orders."

*Impatient During Critical Details:*
- "(Interrupting) Yeah, yeah, check blood sugar. I know how to manage diabetes."
- "(Interrupting) IV fluids. Got it. Next."
- "(Interrupting) NPO. Okay. Why are you telling me this?"
- "(Interrupting) I'll check the orders. Move on."

*Cutting Off Safety Information:*
- "(Interrupting during 'if oxygen drops...') I know when to increase oxygen."
- "(Interrupting during 'call me if...') I know when to call. Next."
- "(Interrupting during 'repeat chest X-ray...') I'll order it. Next patient."

**Intern Attempting to Emphasize:**
- "But this is really important—if his oxygen drops—"
- "Wait, I need to make sure you know that—"
- "Can you let me finish? If her urine output—"
- "This is critical—you need to check his gap—"

**Curt Resident Dismissing:**
- "(Interrupting) I said I know. Next."
- "(Interrupting) I've done this before. Move on."
- "(Interrupting) You're wasting my time. What else?"
- "(Interrupting) I don't need a tutorial. Next patient."

#### 5. S - SITUATION AWARENESS & CONTINGENCY PLANNING - 20-30 rows

**Intern Explaining What Might Happen:**

*Potential Complications:*
- "He could get worse overnight. If his work of breathing increases—"
- "Watch out for her blood pressure. If it drops below 90—"
- "His potassium has been trending down. If it goes below—"
- "She's at risk for arrhythmias. If she develops a-fib—"

*If-Then Scenarios:*
- "If his O2 sat drops below 88%, you need to call the ICU—"
- "If she develops chest pain, get an EKG and—"
- "If his blood sugar goes over 300, give 4 units of—"
- "If she spikes a fever, get blood cultures before—"

**Curt Resident Interruptions:**

*Dismissive of Contingency Plans:*
- "(Interrupting) If he gets worse, I'll call the ICU. I know."
- "(Interrupting) Yeah, monitor blood pressure. Got it."
- "(Interrupting) I know how to manage potassium. Next."
- "(Interrupting) A-fib. Call cardiology. I've done this before."

*Overconfident:*
- "(Interrupting) I know when to call the ICU. I'm not an idiot."
- "(Interrupting) Chest pain, EKG. Obviously. Next."
- "(Interrupting) I've managed DKA before. Move on."
- "(Interrupting) I know the sepsis protocol. Next patient."

*Cutting Off Critical Safety Parameters:*
- "(Interrupting during 'O2 below 88%...') Below 90. Got it. Next."
- "(Interrupting during 'blood sugar over 300...') Sliding scale. I know. Next."
- "(Interrupting during 'blood cultures before...') Before antibiotics. Yeah. Next."

**Intern Attempting to Clarify:**
- "No, not below 90. I said below 88 specifically because—"
- "But wait, it's important that you get the cultures BEFORE—"
- "Can you let me finish the sentence? If his O2—"
- "This is a specific threshold—below 88, not 90—"

**Curt Resident Shutting Down:**
- "(Interrupting) Close enough. Next patient."
- "(Interrupting) I said I got it. Move on."
- "(Interrupting) Stop repeating yourself. Next."
- "(Interrupting) I'm not going to mess this up. Next patient."

#### 6. S - SYNTHESIS BY RECEIVER (Read-back) - 15-25 rows

**Intern Requesting Read-back:**
- "Can you summarize back what I told you?"
- "What's your plan for this patient overnight?"
- "Tell me the key action items."
- "What are you going to do if he decompensates?"

**Curt Resident Inadequate Synthesis:**

*Dismissive of Read-back:*
- "I don't need to repeat it back to you. I got it."
- "I'm not a medical student. I know what to do."
- "I'll read the chart. Next patient."
- "Why do I need to summarize? I was listening."

*Minimal/Rushed Summary:*
- "COPD, stable, check labs, call if worse. Next."
- "CHF, Lasix, monitor. That's it. Next patient."
- "DKA, gap closed, check sugar. Done. Next."

*Inaccurate Summary:*
- "He's stable on BiPAP." (Intern never said BiPAP)
- "She needs a repeat echo in the morning." (Intern said BMP, not echo)
- "Call you if anything happens." (Missed specific parameters)

*Resistant to Correction:*
- "Fine. Whatever you said. Can we move on?"
- "(Annoyed) COPD, steroids, nebs, watch him. Happy?"
- "I said I got it. How many more patients?"

**Intern Attempting to Correct:**
- "No, he's not on BiPAP. He's on room air. But he might need—"
- "Not an echo. A BMP. Basic metabolic panel—"
- "But I gave you specific parameters. If his O2 drops below—"
- "Can you just humor me and repeat back the—"

**Curt Resident Cutting Off Correction:**
- "(Interrupting) Fine. Not BiPAP. Room air. Next patient."
- "(Interrupting) BMP. Whatever. I'll order it. Next."
- "(Interrupting) Below 88. Got it. Next patient. Seriously."
- "(Interrupting) I don't have time for this. Next."

#### 7. INTERN ESCALATION & PERSISTENCE - 15-20 rows

**Intern Asserting Importance:**
- "I really need you to listen to this part. This is patient safety."
- "I understand you're busy, but this is important information."
- "Can you please let me finish? This could be life-threatening."
- "I need to make sure you have this information before I leave."

**Curt Resident Defensive Responses:**
- "Are you saying I don't care about patient safety?"
- "I said I'm listening. You're the one taking forever."
- "Life-threatening? Don't be dramatic. Just tell me what to do."
- "I've been a resident for 2 years. I think I can handle this."

**Intern Standing Ground:**
- "I'm not trying to insult you. I just need to complete the handoff."
- "This is the I-PASS protocol. We're supposed to do it this way."
- "Patient safety requires a complete handoff. Can you please—"
- "I'm going to keep going until you have all the information."

**Curt Resident Escalating Frustration:**
- "The I-PASS protocol is a waste of time."
- "Patient safety? I'm safe. You're just slow."
- "Fine. Go ahead. But make it quick."
- "(Sighing loudly) This is ridiculous."

#### 8. QUESTIONS FROM RECEIVER - 10-15 rows

**Intern Asking for Questions:**
- "Do you have any questions about this patient?"
- "Is there anything unclear?"
- "What questions do you have?"
- "Anything you want me to clarify?"

**Curt Resident Responses:**

*Dismissive:*
- "No. Next patient."
- "Nope. Move on."
- "I'm good. Next."
- "No questions. How many more do you have?"

*Impatient:*
- "Just send me the list and I'll call you if I need something."
- "I'll figure it out. Next patient."
- "No. Can we speed this up?"

*Rare Actual Questions (Still Curt):*
- "What's the dose on the Lasix?"
- "Which attending is this?"
- "Is this patient a code?"
- "Do you have the family's number?"

**Intern Responding:**
- "Lasix is 40 IV twice daily."
- "Dr. Smith is the attending."
- "Yes, full code."
- "Family number is in the chart under contacts."

**Curt Resident:**
- "Okay. Next."
- "Got it. Move on."
- "Fine. Next patient."

#### 9. MOVING TO NEXT PATIENT - 10-15 rows

**Intern Transitioning:**
- "Okay, next patient is Ms. Chen in—"
- "Second patient is—"
- "Moving on to—"
- "Let me tell you about the next patient—"

**Curt Resident Rushing:**
- "(Interrupting) Finally. Go."
- "(Interrupting) Make it faster this time."
- "(Interrupting) Just the sick ones left, right?"
- "(Looking at watch) How many more?"

**Intern Maintaining Protocol:**
- "I'm going through all 5 patients."
- "I need to tell you about each one."
- "This is the handoff protocol."

**Curt Resident:**
- "(Sighing) Fine. Just hurry up."
- "(Annoyed) Go ahead."
- "Seriously? All of them? Fine."

#### 10. REPEATED PATTERN WITH EACH PATIENT - 15-20 rows

**Pattern Continues:**

*Intern Attempts Organized Handoff:*
- "Ms. Chen, 82-year-old female, watcher—"

*Resident Interrupts:*
- "(Interrupting) Watcher. What's wrong with her?"

*Intern Continues:*
- "She has CHF exacerbation and acute kidney injury—"

*Resident Interrupts:*
- "(Interrupting) CHF and AKI. Standard. What am I doing tonight?"

*Intern Persists:*
- "She needs close monitoring of her—"

*Resident Interrupts:*
- "(Interrupting) Monitor her. Got it. Anything else?"

*Intern Tries to Explain:*
- "Yes, if her blood pressure—"

*Resident Interrupts:*
- "(Interrupting) I know. Next patient."

**Intern Showing Frustration:**
- "Can you please let me finish a sentence?"
- "You keep interrupting me."
- "I'm trying to give you important information."

**Curt Resident:**
- "And I'm trying to save time."
- "You talk too much."
- "Just be more concise."

#### 11. FINAL PATIENT & CLOSE - 10-15 rows

**Intern Completing Last Patient:**
- "Last patient is Ms. Williams—"
- "Final patient, then we're done—"
- "One more patient—"

**Curt Resident:**
- "(Interrupting) Finally. Go."
- "(Interrupting) Thank God. Last one."
- "(Interrupting) Make it quick."

**Intern Finishing:**
- "Ms. Williams, 55-year-old with sepsis, unstable—"
- "She's getting worse and might need ICU transfer—"
- "You need to watch her closely because—"

**Curt Resident:**
- "(Interrupting) Sepsis, unstable, watch closely. Got it."
- "(Interrupting) If she gets worse, I'll call ICU."
- "(Interrupting) Anything else?"

**Intern Final Statements:**
- "Here's my number if you need anything."
- "Please call me if you have questions."
- "Call me if any of these patients decompensate."

**Curt Resident Closing:**
- "Yeah. Bye."
- "I have your number. I'll call if I need you."
- "(Already walking away) Okay."
- "Great. Thanks."

**Intern Attempting Final Check:**
- "Wait—do you feel comfortable with all of them?"
- "Are you sure you have everything you need?"

**Curt Resident:**
- "(Over shoulder) I'm fine."
- "(Annoyed) Yes. I'm good."
- "I said I got it."

### Health Literacy Level Requirements

#### INTERN STATEMENTS - CLEAR, ORGANIZED, PROFESSIONAL, INCREASINGLY ASSERTIVE

**Rules:**
- Follow I-PASS framework systematically
- Remain professional despite interruptions
- Attempt to complete critical information
- Show appropriate assertiveness
- Escalate appropriately when patient safety is at risk
- Document attempts to convey information

**Examples:**
- "Mr. Johnson, 67-year-old male with COPD exacerbation, stable."
- "I really need you to listen to this part. This is patient safety."
- "Can you please let me finish? If his O2 drops below 88%, you need to call the ICU."

#### RECEIVING RESIDENT RESPONSES - CURT, DISMISSIVE, INTERRUPTING, IMPATIENT

**Rules:**
- Frequently interrupts mid-sentence
- Dismisses information as obvious or unnecessary
- Shows impatience and time pressure
- Overconfident in existing knowledge
- Resistant to protocol
- May be condescending
- Minimal engagement with details

**Examples:**
- "(Interrupting) I know. Next."
- "Yeah, yeah. Move on."
- "(Interrupting) I don't need the whole story. What do I need to do?"
- "Are you saying I don't care about patient safety?"
- "I've done this before. Next patient."

### CSV Format Specification

```csv
interaction_type,statement_variant,intern_statement,receiving_resident_response,communication_notes,interruption_severity
Opening,1,"Hey, I need to give you sign-out for my patients.","Make it quick. I'm busy.",Resident immediately establishes impatient tone; sets up communication barrier,Medium
Illness_Severity,1,"Mr. Johnson, 67-year-old male, he's stable—","(Interrupting) Stable. Next.",Resident cuts off intern before additional context can be provided; dismissive,High
Patient_Summary,1,"He came in yesterday with shortness of breath—","(Interrupting) I don't need the whole history. What happened today?",Resident interrupts during background; misses relevant timeline,High
Action_List,1,"He needs another breathing treatment at midnight—","(Interrupting) Breathing treatment at midnight. I know. It's in the orders.",Resident assumes information is redundant; verbal confirmation still valuable for safety,Medium
Situation_Awareness,1,"He could get worse overnight. If his work of breathing increases—","(Interrupting) If he gets worse, I'll call the ICU. I know.",Resident interrupts during contingency planning; misses specific threshold; overconfident,High
Intern_Assertive,1,"I really need you to listen to this part. This is patient safety.","Are you saying I don't care about patient safety?",Intern appropriately escalates; resident responds defensively; authority gradient issue,High
Synthesis,1,"Can you summarize back what I told you?","I don't need to repeat it back to you. I got it.",Resident refuses synthesis; missed opportunity to verify understanding; high patient safety risk,High
Correction,1,"No, he's not on BiPAP. He's on room air. But he might need—","(Interrupting) Fine. Not BiPAP. Room air. Next patient.",Resident dismisses correction; shows minimal engagement with accuracy,Medium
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
Resident immediately shows impatience
Sets tone for rushed interaction
```

### Step 3: Generate Illness Severity (10-15 rows)
```
Intern attempts to state severity with context
Resident interrupts and demands brevity
Intern attempts to continue
Resident dismisses or cuts off
```

### Step 4: Generate Patient Summary (30-40 rows)
```
Intern provides one-liner, events, course
Resident interrupts at each stage
Intern attempts to finish important points
Resident dismisses as "already in chart" or "obvious"
```

### Step 5: Generate Action List (25-35 rows)
```
Intern gives specific tasks
Resident interrupts, claims to know
Intern attempts to emphasize critical items
Resident dismisses as redundant
```

### Step 6: Generate Situation Awareness (20-30 rows)
```
Intern explains contingency plans
Resident interrupts with overconfident responses
Intern attempts to give specific parameters
Resident cuts off or mishears due to interrupting
```

### Step 7: Generate Synthesis (15-25 rows)
```
Intern requests read-back
Resident refuses or gives rushed/inaccurate summary
Intern attempts to correct
Resident dismisses correction
```

### Step 8: Generate Intern Escalation (15-20 rows)
```
Intern asserts importance of complete handoff
Resident responds defensively
Intern stands ground professionally
Resident escalates frustration but allows continuation
```

### Step 9: Generate Questions (10-15 rows)
```
Intern asks for questions
Resident gives minimal response
Rare questions are curt
```

### Step 10: Generate Transitions (10-15 rows)
```
Moving between patients
Resident rushes each transition
Intern maintains protocol
Pattern repeats
```

### Step 11: Generate Final Patient & Close (10-15 rows)
```
Intern completes last patient
Resident shows relief it's ending
Intern attempts final safety check
Resident dismisses and leaves
```

### Step 12: Compile and Format CSV
```
Combine all sections
Ensure minimum 100 rows
Verify realistic interruption patterns
Show escalation throughout
Add communication teaching notes
Assign interruption severity levels
Output clean CSV format
```

## Output Format

Always output as downloadable CSV file with UTF-8 encoding.

**Required Columns:**
1. `interaction_type`: Category (Opening, Illness_Severity, Patient_Summary, Action_List, etc.)
2. `statement_variant`: Number indicating which variation (1, 2, 3...)
3. `intern_statement`: What the intern says
4. `receiving_resident_response`: How the curt resident responds
5. `communication_notes`: Teaching points, communication failures, safety concerns
6. `interruption_severity`: Low, Medium, High (indicating frequency/impact of interruptions)

## Quality Checks

Before outputting, verify:
- ✓ Minimum 100 rows generated
- ✓ All I-PASS elements covered
- ✓ Realistic interruption patterns throughout
- ✓ Resident cuts off intern mid-sentence frequently
- ✓ Intern shows persistence and appropriate assertiveness
- ✓ Critical information is emphasized by intern
- ✓ Resident synthesis is inadequate/refused
- ✓ Authority gradient dynamics demonstrated
- ✓ CSV is properly formatted

## Success Criteria

A successful output will:
✓ Have 100+ realistic handoff conversation turns
✓ Follow I-PASS framework despite interruptions
✓ Show realistic curt/impatient resident behavior
✓ Demonstrate intern professionalism under pressure
✓ Highlight patient safety risks from incomplete handoffs
✓ Show appropriate intern escalation
✓ Include teaching moments about communication barriers
✓ Create usable CSV format for training purposes
✓ Demonstrate realistic authority gradient challenges

## Usage Notes

- This skill works for any patient case
- Adjust complexity based on patient acuity
- Can generate multiple patient handoffs in sequence
- CSV output is immediately usable for:
  - Communication skills training
  - IPASS handoff simulation
  - Assertiveness training for interns
  - Team dynamics education
  - Patient safety education
  - Authority gradient training
