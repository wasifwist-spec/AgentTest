# Error Disclosure Conversation Database Generator

## Overview
Generate comprehensive error disclosure conversation question-answer pairs for medical education and training. Creates extensive CSV databases with 100+ rows per case covering diagnostic errors, diagnostic delays, and bad outcome discussions with appropriate communication frameworks and patient/family responses at appropriate health literacy levels.

## When to Use This Skill
- User provides a medical error scenario, diagnostic delay case, or adverse outcome
- User requests "make error disclosure conversation", "generate disclosure training case", "create difficult conversation database"
- User mentions creating training data for error disclosure, patient safety conversations, or breaking bad news
- User wants realistic patient/family emotional responses and physician communication patterns

## Three Scenario Types

### 1. Diagnostic Error Disclosure
- Wrong diagnosis was made
- Correct diagnosis was missed initially
- Patient received wrong treatment as a result
- Disclosure focuses on the error, impact, corrective actions

### 2. Diagnostic Delay Disclosure
- Correct diagnosis was delayed (not wrong, just late)
- Patient experienced progression during delay period
- Disclosure focuses on timeline, contributing factors, current status

### 3. Bad Outcome Discussion
- Treatment complication occurred despite appropriate care
- Unexpected disease progression
- Known risk materialized
- Disclosure focuses on what happened, why, and next steps

## Core Functionality

### Input Processing
When user provides an error/delay/outcome scenario:
1. Parse the clinical situation (original presentation, error/delay/outcome, current status)
2. Identify key facts (timeline, decisions made, outcome severity, contributing factors)
3. Determine disclosure approach (transparency level, apology framework, corrective actions)
4. Map out complete disclosure conversation pathway

### Output Structure
Generate CSV with these column headers:
```
interaction_type,question_variant,physician_statement,patient_family_response,communication_notes,response_emotional_level
```

### Interaction Types to Generate (100+ rows minimum)

#### 1. OPENING & SETTING THE STAGE - 10-15 rows

**Establishing Privacy:**
- "I've asked to meet with you in private because I need to talk with you about something important."
- "Thank you for coming to meet with me. I wanted to talk with you somewhere quiet and private."
- "I appreciate you taking the time to sit down with me. What I need to discuss is important."

**Checking Understanding:**
- "Before we start, can you tell me what you understand about what's been happening?"
- "What have the other doctors told you so far?"
- "What's your understanding of the situation right now?"

**Introducing the Conversation:**
- "I need to talk with you about something that didn't go the way we wanted."
- "Something has happened that I need to explain to you."
- "I have some difficult news to share with you about your care."

#### 2. DISCLOSURE OF THE ERROR/DELAY/OUTCOME - 20-30 rows

**THE DISCLOSURE STATEMENT - Multiple variations for each scenario type**

**For Diagnostic Error:**
- "I need to tell you that we made a mistake in your diagnosis."
- "When you first came to see us, we thought you had [wrong diagnosis], but we now know that you actually have [correct diagnosis]."
- "I'm very sorry to tell you that we missed your diagnosis initially."
- "We made an error. We didn't recognize that you had [correct diagnosis] when you first came to us."
- "Looking back at your case, we should have diagnosed you with [correct diagnosis] earlier, but we didn't."

**For Diagnostic Delay:**
- "I need to talk with you about the timeline of your diagnosis."
- "There was a delay in figuring out what was causing your symptoms."
- "It took us longer than it should have to diagnose your condition."
- "Your diagnosis was delayed, and I want to explain what happened."
- "We didn't make the diagnosis as quickly as we should have."

**For Bad Outcome:**
- "I need to tell you that something happened during your treatment that we didn't expect."
- "Unfortunately, you've had a complication from your procedure."
- "Something has happened that is not the outcome we were hoping for."
- "I have some difficult news about what happened during your surgery."
- "Your condition has gotten worse despite our treatment, and I need to explain what's happened."

**Patient/Family Immediate Responses (4th grade level, highly emotional):**

*Shock/Denial:*
- "What? I don't understand. What are you saying?"
- "No. That can't be right. How did this happen?"
- "Wait. What? Say that again."
- "Are you telling me you made a mistake?"

*Anger:*
- "How could you let this happen? You're supposed to help people!"
- "This is your fault! You should have known!"
- "I trusted you! How could you mess this up?"
- "Are you kidding me right now? This is unbelievable!"

*Fear/Anxiety:*
- "Oh my God. What does this mean? Am I going to die?"
- "What happens now? Can you fix this?"
- "Is my husband going to be okay?"
- "I'm so scared. What do we do?"

*Sadness/Despair:*
- "I can't believe this. This is terrible."
- "Why did this happen to us?"
- "(Crying) I don't know what to say."
- "This is the worst thing I could imagine."

*Confusion/Processing:*
- "I don't understand. Can you explain it again?"
- "Wait, so when did this happen?"
- "I'm trying to understand. You're saying..."
- "Let me get this straight..."

#### 3. EXPLAINING WHAT HAPPENED - 25-35 rows

**Timeline Explanation:**
- "Let me walk you through what happened and when."
- "Here's the timeline of what occurred..."
- "When you first came to us on [date], we thought..."
- "Let me explain step by step what took place."

**Error Details (for diagnostic error):**
- "When you came in with [symptoms], we thought it was [wrong diagnosis]."
- "We didn't order [test that would have found it] at that time."
- "Looking back, the signs of [correct diagnosis] were there, but we missed them."
- "Your [symptom] should have made us think of [correct diagnosis], but we focused on [wrong diagnosis] instead."

**Delay Details (for diagnostic delay):**
- "Your test results took [time period] to come back."
- "We didn't follow up on your imaging study when we should have."
- "There was a breakdown in communication between [departments/physicians]."
- "Your symptoms were subtle at first, and we didn't recognize them as serious right away."

**Outcome Details (for bad outcome):**
- "During the procedure, [what happened] occurred."
- "The complication happened because [explanation]."
- "Your body reacted to [treatment] in a way we didn't expect."
- "Despite our best efforts, [outcome] happened."

**Patient/Family Follow-up Questions:**
- "Why didn't you catch this sooner?"
- "Who made this mistake?"
- "Did someone do something wrong?"
- "Was this preventable?"
- "What would have happened if you found it earlier?"
- "How long has this been going on?"
- "Did you do the wrong treatment because of the wrong diagnosis?"
- "Is this going to happen to other people?"

#### 4. ACKNOWLEDGING IMPACT - 15-20 rows

**Recognition of Harm:**
- "I know this has caused you harm, and I am deeply sorry for that."
- "Because of this delay, your disease has progressed, and I know that's very difficult to hear."
- "This error has affected your health and your life, and I take full responsibility."
- "I understand that this has caused you pain and suffering."

**Validation of Emotions:**
- "I can see you're very upset, and you have every right to be."
- "Your anger is completely understandable."
- "I would feel the same way if this happened to me or my family."
- "I know this is incredibly difficult and frightening for you."

**Empathetic Statements:**
- "I am so sorry this happened to you."
- "This should not have happened."
- "I wish I could go back and do things differently."
- "You deserved better care than this."

**Patient/Family Emotional Responses:**
- "Sorry doesn't fix this! My wife is worse because of you!"
- "You're sorry? That's supposed to make me feel better?"
- "(Crying) I can't believe this is happening."
- "I just want to know my mom is going to be okay."
- "Why should I believe anything you say now?"

#### 5. TAKING RESPONSIBILITY - 10-15 rows

**Ownership Statements:**
- "This was our mistake, and I take responsibility for it."
- "We should have done better, and I'm accountable for that."
- "This is on us. We failed to give you the care you deserved."
- "I am responsible for making sure you got the right diagnosis, and I didn't do that."

**No Excuses:**
- "There's no excuse for what happened."
- "I'm not going to make excuses. We made an error."
- "While [contributing factor] played a role, ultimately this is our responsibility."

**System vs Individual (when appropriate):**
- "This wasn't about one person making a mistake. Our system failed you."
- "While I was your doctor, this involved failures at multiple levels."
- "The way our processes work allowed this to happen, and we need to fix that."

**Patient/Family Accountability Questions:**
- "Who exactly is responsible for this?"
- "Are you going to get in trouble for this?"
- "Is someone going to lose their job?"
- "What happens to the person who made this mistake?"

#### 6. EXPLAINING CURRENT MEDICAL STATUS - 20-25 rows

**Where We Are Now:**
- "Let me explain where things stand right now with your health."
- "Here's what we know about your current condition..."
- "Right now, you have [correct diagnosis/current status]."

**Impact of Error/Delay:**
- "Because we didn't diagnose this earlier, the cancer has spread to [location]."
- "The delay meant that [outcome] happened that might have been prevented."
- "If we had caught this sooner, we could have [alternative treatment]."
- "The wrong treatment didn't help you, and during that time your condition progressed."

**Prognosis Discussion:**
- "Here's what we expect to happen going forward..."
- "The outlook is [prognosis] based on where we are now."
- "We can still treat this, but the treatment will be [description]."

**Patient/Family Medical Questions:**
- "What exactly do I have now?"
- "Is this cancer? How bad is it?"
- "Can you still fix this?"
- "Am I going to die from this?"
- "What would have happened if you found it earlier?"
- "Is it too late now?"
- "How much worse is it because of the delay?"

#### 7. CORRECTIVE ACTION PLAN - 15-20 rows

**Immediate Next Steps:**
- "Here's what we're going to do right away to help you..."
- "We've already started [corrective action]."
- "The first thing we need to do is [action]."
- "I've consulted with [specialist] and we have a plan."

**Treatment Modifications:**
- "We're switching your treatment to [new treatment]."
- "You'll need [procedure/medication] now to address this."
- "We're going to monitor you much more closely going forward."

**Monitoring Plans:**
- "We're going to see you every [time period] to check on your progress."
- "We'll be doing [tests] regularly to make sure we catch any changes."
- "I will personally follow your case closely."

**Patient/Family Questions About Plan:**
- "What happens next?"
- "What treatment do I need now?"
- "How do we fix this?"
- "Who's going to take care of me now?"
- "Can I see a different doctor?"
- "Should I go somewhere else for treatment?"

#### 8. SYSTEM IMPROVEMENTS & PREVENTION - 10-15 rows

**What We're Learning:**
- "We're reviewing what happened to understand all the factors that contributed."
- "We're looking at our processes to see how we can prevent this in the future."
- "I've already met with my colleagues to discuss this case."

**Changes Being Made:**
- "We're implementing [specific change] so this doesn't happen to anyone else."
- "We're improving our [process/system] based on what happened with you."
- "Your case has already led to changes in how we [practice/protocol]."

**Commitment to Safety:**
- "We take this very seriously and are committed to learning from it."
- "Patient safety is our highest priority, and we failed you. We're working to do better."

**Patient/Family Response:**
- "That doesn't help me now."
- "What about other people this happened to?"
- "How do I know you'll actually change things?"
- "I don't want this to happen to anyone else."

#### 9. ADDRESSING PATIENT/FAMILY CONCERNS - 20-25 rows

**Trust Rebuilding:**
- "I understand if you've lost trust in me, and I want to work to earn it back."
- "You have every reason to question my judgment, and I respect that."
- "If you'd like a second opinion or a different doctor, I completely understand."

**Offering Choices:**
- "Would you like me to continue as your doctor, or would you prefer someone else?"
- "I can refer you to [specialist/other institution] if you'd like another opinion."
- "You're in control of your care moving forward. What would you like to do?"

**Support Offers:**
- "Is there anything else I can do to help you right now?"
- "Would it help to have [support person/resource] talk with you?"
- "I want to make sure all your questions are answered. What else do you need to know?"

**Patient/Family Concerns:**
- "I want a different doctor. I can't trust you anymore."
- "Should I get a lawyer?"
- "How do I know you're telling me the truth now?"
- "What about the bills? I'm not paying for your mistake."
- "I want to file a complaint. How do I do that?"
- "Can I get my records?"

#### 10. DOCUMENTATION & FOLLOW-UP - 10-12 rows

**What's Being Documented:**
- "I'm documenting everything we've discussed in your medical record."
- "This conversation and everything we've talked about will be in your chart."
- "We're creating a complete record of what happened."

**Follow-up Plan:**
- "I'd like to meet with you again in [timeframe] to see how you're doing."
- "We'll check in with you regularly to make sure you're getting the care you need."
- "Please call me anytime if you have more questions."

**Resources Provided:**
- "Here's my direct number if you need to reach me."
- "I'm giving you information about patient advocacy services."
- "Here are the resources available to you for support."

**Patient/Family Administrative Questions:**
- "What do I need to do now about paperwork?"
- "Who do I call if I have more questions?"
- "When will I see you again?"
- "Can I record our next conversation?"

#### 11. CLOSING THE CONVERSATION - 10-12 rows

**Checking Understanding:**
- "Can you tell me what you understand about what we've discussed?"
- "What questions do you still have?"
- "Is there anything I haven't explained clearly?"

**Reaffirming Commitment:**
- "I'm committed to your care and to making this right as much as possible."
- "You have my word that we'll do everything we can for you."
- "I will personally make sure you get the best care moving forward."

**Final Apology:**
- "Again, I am deeply sorry for what happened."
- "I know sorry doesn't fix this, but I truly am sorry."
- "You deserved better, and I apologize."

**Patient/Family Final Responses:**
- "I need time to think about all this."
- "I'm still so upset. I don't know what to say."
- "Thank you for being honest, I guess."
- "I just want my mom to get better now."
- "(Silent, crying)"
- "We'll be talking to a lawyer."

### Health Literacy Level Requirements

#### PHYSICIAN STATEMENTS - CLEAR, COMPASSIONATE, NON-DEFENSIVE

**Rules:**
- Use clear, direct language (avoid medical jargon unless necessary)
- Be concrete and specific
- Take responsibility without hedging
- Show empathy and respect
- No defensive language
- No minimizing
- 8th-10th grade reading level

**Examples:**
- ❌ "There was a differential diagnostic consideration that was not adequately pursued."
- ✅ "We made a mistake. We thought you had the flu, but you actually had pneumonia."

- ❌ "The clinical presentation was atypical."
- ✅ "Your symptoms were confusing, but we should have done more tests."

- ❌ "An adverse event occurred during the procedure."
- ✅ "You had a complication during surgery. I need to explain what happened."

#### PATIENT/FAMILY RESPONSES - 4TH GRADE READING LEVEL, EMOTIONALLY RAW

**Rules:**
- Simple, common words
- Short sentences
- Highly emotional content
- Realistic grief, anger, fear, confusion
- May include profanity (mild) when very upset
- Flesch-Kincaid Grade Level: 4.0 or below

**Examples:**
- "What? No! This can't be happening!"
- "You messed up! My dad could die because of you!"
- "I don't understand. Can you say that again slower?"
- "(Crying) I'm so scared. What do we do now?"
- "How could this happen? You're doctors!"

**Emotional Progression Examples:**

*Initial Shock:*
- "What? What are you saying?"
- "I don't understand."
- "Wait. Say that again."

*Anger Escalation:*
- "This is YOUR fault!"
- "You should have known better!"
- "I can't believe this! This is so wrong!"

*Grief Expression:*
- "(Crying)"
- "Why us? Why did this happen?"
- "I can't deal with this right now."

*Processing/Acceptance:*
- "Okay. I'm trying to understand."
- "So what happens now?"
- "I need time to think about this."

### Question Variation Strategy

For each disclosure element, generate 3-5 different ways physicians might phrase it:

**Example for Opening:**
1. "I need to talk with you about something difficult."
2. "I have some hard news to share with you."
3. "I need to discuss something important that happened."
4. "There's something I need to explain to you."

**Example for Taking Responsibility:**
1. "This was our mistake, and I take responsibility."
2. "We made an error, and I'm accountable for that."
3. "I own this. We should have done better."
4. "This is on me. I should have caught this."

### Communication Framework Requirements

1. **SPIKES Protocol Elements**: Setting, Perception, Invitation, Knowledge, Empathy, Summary
2. **Four Rs of Error Disclosure**: Recognition, Responsibility, Remedy, Remain available
3. **Transparency**: Full disclosure of facts without hiding details
4. **Accountability**: Clear ownership without blame-shifting
5. **Empathy**: Genuine emotional connection and validation
6. **Patient-Centered**: Focus on patient needs, not institutional protection

### CSV Format Specification

```csv
interaction_type,question_variant,physician_statement,patient_family_response,communication_notes,response_emotional_level
Opening_Privacy,1,"I've asked to meet with you in private because I need to talk with you about something important.","Okay... what's going on? Is everything alright?","Establishes privacy and prepares patient for serious conversation; appropriate setting",Concerned_Anxious
Disclosure_Error,1,"I need to tell you that we made a mistake in your diagnosis.","What? What do you mean you made a mistake?","Direct disclosure statement; uses clear 'mistake' language; no hedging; triggers immediate shock response",Shock_Denial
Disclosure_Error,2,"When you first came to see us, we thought you had a stomach bug, but we now know that you actually have appendicitis.","Oh my God. Are you serious? How did you not know that?","Concrete explanation of wrong vs correct diagnosis; patient responds with disbelief and questioning",Shock_Anger
Impact_Recognition,1,"Because of this delay, your cancer has spread, and I am deeply sorry for that.","(Crying) No. This is bad. This is really bad.","Physician acknowledges specific harm caused; expresses genuine remorse; patient processes devastating news",Grief_Fear
Responsibility,1,"This was our mistake, and I take responsibility for it. There's no excuse.","You're damn right it was a mistake! This is YOUR fault!","Clear ownership; no defensive language; validates patient's right to anger; uses 'our/my' language",Anger_High
Current_Status,1,"Right now, you have stage 3 colon cancer. If we had caught it earlier when you first came in, it would have been stage 1.","So it's worse because you messed up. It's worse because of you.","Explains current prognosis and impact of delay; patient connects outcome to error; justified anger",Anger_Sadness
Plan_Next_Steps,1,"Here's what we're going to do right away. We're starting chemotherapy next week and I've consulted with the best oncologist in our system.","I don't know if I want you taking care of me anymore.","Presents action plan; patient questions trust; reasonable response that needs to be honored",Distrust_Processing
Support_Choice,1,"I completely understand if you'd like a different doctor or want to get care somewhere else. You're in control of what happens next.","I need to think about it. This is too much right now.","Offers patient autonomy; physician non-defensive; patient needs processing time; appropriate response",Overwhelmed_Uncertain
```

## Step-by-Step Workflow

### Step 1: Scenario Analysis
```
Input: User provides error/delay/outcome scenario
Action: Parse and extract:
- Type (diagnostic error, delay, or bad outcome)
- Original presentation
- What went wrong
- Contributing factors
- Current patient status
- Severity of impact
- Emotional complexity
```

### Step 2: Generate Opening (10-15 rows)
```
For each opening element:
  Generate 3-5 statement variations
  Create realistic patient/family responses
  Include emotional progression
  Range from anxious to fearful
```

### Step 3: Generate Disclosure Statement (20-30 rows)
```
For the specific scenario type:
  Generate direct disclosure variations
  Create immediate shock/anger/denial responses
  Include follow-up clarifying questions from patient/family
  Show escalating emotional intensity
```

### Step 4: Generate Explanation (25-35 rows)
```
Timeline explanation with variations
Error/delay/outcome details
Patient questions about what happened
Responses showing confusion, anger, processing
```

### Step 5: Generate Impact Acknowledgment (15-20 rows)
```
Recognition of harm statements
Validation of emotions
Empathetic responses
Patient expressions of grief, anger, fear
```

### Step 6: Generate Responsibility Taking (10-15 rows)
```
Ownership statements (varied)
No excuses language
System vs individual explanations when appropriate
Patient accountability questions
```

### Step 7: Generate Medical Status Update (20-25 rows)
```
Current condition explanation
Impact of error/delay
Prognosis discussion
Patient medical questions and concerns
```

### Step 8: Generate Corrective Plan (15-20 rows)
```
Immediate next steps
Treatment modifications
Monitoring plans
Patient questions about plan
Trust concerns
```

### Step 9: Generate System Improvements (10-15 rows)
```
What we're learning statements
Changes being made
Patient responses (skepticism, concern for others)
```

### Step 10: Generate Concern Addressing (20-25 rows)
```
Trust rebuilding attempts
Offering choices
Support offers
Patient expressions of distrust, legal concerns, transfer requests
```

### Step 11: Generate Documentation & Follow-up (10-12 rows)
```
Documentation explanation
Follow-up plans
Resources provided
Administrative questions
```

### Step 12: Generate Closing (10-12 rows)
```
Understanding checks
Reaffirming commitment
Final apology
Patient final responses (processing, ongoing anger, uncertainty)
```

### Step 13: Compile and Format CSV
```
Combine all sections
Ensure minimum 100 rows
Verify emotional progression is realistic
Add communication_notes for teaching points
Assign emotional_level labels
Output clean CSV format
```

## Output Format

Always output as downloadable CSV file with UTF-8 encoding.

**Required Columns:**
1. `interaction_type`: Category (Opening_Privacy, Disclosure_Error, Impact_Recognition, etc.)
2. `question_variant`: Number indicating which variation (1, 2, 3...)
3. `physician_statement`: What the physician says
4. `patient_family_response`: How patient/family responds
5. `communication_notes`: Teaching points, communication framework elements, rationale
6. `response_emotional_level`: Emotional state (Shocked, Angry_High, Grief_Fear, Processing_Calm, etc.)

## Scenario-Specific Customization

### Diagnostic Error Cases

**Include:**
- Wrong diagnosis clearly stated
- Correct diagnosis clearly stated
- Why the error occurred (missed signs, wrong test, misinterpretation)
- Impact of wrong treatment received
- Timeline of when error was discovered
- Severity escalation due to error

**Example Errors:**
- Missed MI (thought GERD)
- Missed cancer (thought benign)
- Missed meningitis (thought flu)
- Missed PE (thought anxiety)
- Missed appendicitis (thought gastroenteritis)

### Diagnostic Delay Cases

**Include:**
- When diagnosis should have been made
- When diagnosis was actually made
- Contributing delay factors (lost results, communication breakdown, system issues)
- Disease progression during delay
- Impact of delay on prognosis
- Less intense anger (not "wrong" but "late")

**Example Delays:**
- Lab result not followed up
- Imaging not reviewed for weeks
- Referral lost in system
- Biopsy delayed
- Communication breakdown between departments

### Bad Outcome Cases

**Include:**
- What procedure/treatment was performed
- What complication occurred
- Was it a known risk vs. preventable error
- Current patient status
- Prognosis impact
- Different emotional tenor (sadness more than anger if not preventable)

**Example Outcomes:**
- Surgical complication (bleeding, infection, organ injury)
- Medication reaction
- Disease progression despite treatment
- Treatment failure
- Unexpected deterioration

## Quality Checks

Before outputting, verify:
- ✓ Minimum 100 rows generated
- ✓ Clear disclosure statement appears early
- ✓ Responsibility is taken explicitly (no hedging)
- ✓ Emotional progression is realistic
- ✓ Patient/family responses use 4th grade language
- ✓ Physician statements are clear, non-defensive
- ✓ All elements of disclosure framework included
- ✓ Multiple variations of key statements
- ✓ Appropriate range of emotions (shock, anger, grief, fear, confusion, processing)
- ✓ CSV is properly formatted

## Example Invocation

**User Input:**
"Make error disclosure conversation for diagnostic error - patient came in with chest pain, diagnosed with GERD, actually had MI. Delayed diagnosis by 3 days, patient now has significant heart damage."

**Claude Response:**
"I'll generate a comprehensive error disclosure conversation database for this diagnostic error case. This will include 100+ rows covering the complete disclosure conversation from opening through closing, with realistic emotional responses and appropriate communication framework.

[Generate complete CSV following all specifications above]

I've created 132 conversation turns for this diagnostic error disclosure covering:
- 12 opening and setting the stage statements
- 28 disclosure statements explaining the error (GERD misdiagnosis vs actual MI)
- 26 explanation of what happened and why (chest pain attribution, missed EKG/troponin)
- 18 impact acknowledgment (heart damage, delayed treatment consequences)
- 12 responsibility taking (clear ownership, no excuses)
- 22 current medical status explanation (current EF, damage extent, prognosis)
- 16 corrective plan (cardiology consultation, new treatment plan, close monitoring)
- 14 addressing concerns (trust issues, second opinion offers, legal questions)

The patient/family responses show realistic emotional progression from initial shock ('What? You thought it was heartburn?'), to anger ('My husband could have died because you thought it was GERD!'), to fear ('Is his heart going to recover?'), to processing ('I need time to think about all this').

The physician statements follow error disclosure best practices: clear acknowledgment of the specific error, genuine apology, explanation without excuses, taking responsibility, and outlining corrective actions. All patient responses use 4th-grade vocabulary while physician statements are clear and compassionate without medical jargon.

You can now use this CSV for error disclosure training, communication skills assessment, or standardized patient simulations."

## Advanced Features

### Emotional Complexity Layers:
- Initial shock and denial
- Escalating anger
- Bargaining questions ("What if...?")
- Deep grief
- Fear about future
- Processing and acceptance
- Residual distrust

### Cultural Considerations:
- Family spokesperson dynamics
- Different expression of emotions across cultures
- Collectivist vs individualist communication
- Interpreter involvement when needed

### Multiple Family Members:
- Spouse responses
- Adult children responses
- Elderly parent responses
- Different family members with different reactions

### Legal Awareness:
- Patient mentions lawyers
- Physician maintains transparency
- Documentation discussions
- Patient advocacy resources

## Error Prevention

**Common Mistakes to Avoid:**
1. ❌ Using defensive language ("We did everything we could")
2. ❌ Making excuses for the error
3. ❌ Blaming other providers or systems
4. ❌ Minimizing patient emotions
5. ❌ Using medical jargon in disclosure
6. ❌ Not taking clear responsibility
7. ❌ Patient responses that are too calm/accepting
8. ❌ Unrealistic emotional progression

## Success Criteria

A successful output will:
✓ Have 100+ realistic conversation turns
✓ Cover complete disclosure from opening through closing
✓ Use clear, non-defensive physician language
✓ Include realistic, emotionally appropriate patient/family responses
✓ Show appropriate emotional progression
✓ Follow error disclosure communication frameworks
✓ Take clear responsibility without hedging
✓ Include 3-5 variations of key statements
✓ Use 4th grade language for patient/family responses
✓ Provide comprehensive communication teaching notes
✓ Create usable CSV format for training purposes

## Usage Notes

- This skill works for any error/delay/outcome scenario
- Adjust severity and emotional intensity based on case
- Can generate multiple scenarios in one session
- CSV output is immediately usable for:
  - Communication skills training
  - Error disclosure simulation
  - Standardized patient scenarios
  - Medical-legal training
  - Patient safety education
  - Breaking bad news workshops

## Maintenance

When communication best practices change:
- Update disclosure frameworks
- Revise accountability language
- Ensure cultural sensitivity
- Verify legal compliance considerations
