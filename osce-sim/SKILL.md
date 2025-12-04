# Clinical Encounter Q&A Database Generator

## Overview
Generate comprehensive OSCE-style patient encounter question-answer pairs for medical education. Creates extensive CSV databases with 100+ rows per case covering history-taking, physical examination, diagnostics, and patient education with appropriate health literacy levels.

## When to Use This Skill
- User provides a patient disease presentation or clinical scenario
- User requests "make question answer pairs", "generate OSCE case", "create patient encounter database"
- User mentions creating training data for clinical simulations
- User wants hypothesis-driven clinical questioning scenarios

## Core Functionality

### Input Processing
When user provides a disease presentation:
1. Parse the clinical scenario (chief complaint, disease/constellation of diseases)
2. Identify key clinical features (symptoms, signs, risk factors, complications)
3. Determine appropriate differential diagnoses
4. Map out complete clinical workup pathway

### Output Structure
Generate CSV with these column headers:
```
interaction_type,question_variant,doctor_action,patient_response,clinical_notes,response_accuracy_level
```

### Interaction Types to Generate (100+ rows minimum)

#### 1. HISTORY OF PRESENT ILLNESS (HPI) - 45-65 rows
Use OLDCARTS/OPQRST framework with multiple question variations, followed by hypothesis-driven differential diagnosis questions:

**Onset:**
- "When did this start?"
- "How long have you had this problem?"
- "When did you first notice this?"
- "Tell me when this began"

**Location/Localization:**
- "Where does it hurt?"
- "Can you point to where you feel this?"
- "Show me exactly where the problem is"

**Duration:**
- "How long does it last?"
- "Does it come and go or is it constant?"
- "How many minutes/hours does each episode last?"

**Character:**
- "What does it feel like?"
- "Can you describe the sensation?"
- "Is it sharp, dull, burning, aching?"

**Aggravating factors:**
- "What makes it worse?"
- "Does anything bring it on?"
- "Is there anything that triggers it?"

**Relieving factors:**
- "What makes it better?"
- "Does anything help?"
- "Have you found anything that relieves it?"

**Timing:**
- "Does it happen at certain times?"
- "Is it there all the time?"
- "When during the day is it worst?"

**Severity:**
- "On a scale of 1-10, how bad is it?"
- "How much does this bother you?"
- "Does it interfere with your daily activities?"

**Hypothesis-Driven Differential Diagnosis Questions (15-25 rows):**

CRITICAL: After completing OLDCARTS/OPQRST, ask targeted questions to RULE IN or RULE OUT competing diagnoses. This demonstrates clinical reasoning and systematic differential diagnosis thinking. These questions should be asked BEFORE moving to the comprehensive Review of Systems.

Organize questions by likelihood:
1. **Most Likely Diagnosis** - Questions that support primary diagnosis
2. **Less Likely But Important** - Questions for reasonable differentials
3. **Unlikely But Cannot Miss** - Questions for dangerous/emergent conditions
4. **Must Rule Out** - Questions for conditions requiring specific treatment

**Framework for Differential Diagnosis Questioning:**

For the primary presentation, identify 4-6 key competing diagnoses and ask discriminating questions:

**Example: Chest Pain Presentation**

*Most Likely (Acute Coronary Syndrome):*
- "Do you feel short of breath?"
- "Are you sweating or feeling clammy?"
- "Does the pain go to your arm, jaw, or back?"
- "Have you had heart problems before?"

*Less Likely (Pulmonary Embolism):*
- "Have you been on a long flight or car ride recently?"
- "Any surgery in the past few weeks?"
- "Are you on birth control pills?"
- "Any leg swelling or pain?"

*Unlikely But Cannot Miss (Aortic Dissection):*
- "Did the pain start suddenly like something tearing?"
- "Is the pain worst in your back between your shoulder blades?"
- "Do you have high blood pressure?"

*Must Rule Out (GERD vs Cardiac):*
- "Does the pain get better when you take antacids?"
- "Does it happen after eating?"
- "Do you get a sour taste in your mouth?"

**Example: Diarrhea Presentation**

*Most Likely (Viral Gastroenteritis):*
- "Has anyone else you know been sick with diarrhea?"
- "Did anyone in your family have similar symptoms?"
- "Have you been around sick people?"

*Less Likely (Food Poisoning):*
- "Did you eat anything that tasted bad or spoiled?"
- "Did anyone who ate with you get sick?"
- "What was the last meal before this started?"
- "Did you eat any raw or undercooked food?"

*Must Rule Out (Parasitic Infection - Giardia):*
- "Have you traveled anywhere recently?"
- "Did you drink water from a lake, stream, or well?"
- "Have you been camping or hiking?"
- "Did you drink tap water in another country?"

*Must Rule Out (Inflammatory Bowel Disease):*
- "Have you seen any blood in your stool?"
- "Do you have belly pain with the diarrhea?"
- "Have you lost weight recently?"
- "Does anyone in your family have Crohn's disease or ulcerative colitis?"

*Must Rule Out (C. difficile):*
- "Have you taken antibiotics recently?"
- "Have you been in the hospital lately?"

**Example: Headache Presentation**

*Most Likely (Tension Headache):*
- "Does your whole head hurt or just one side?"
- "Does it feel like a tight band around your head?"
- "Have you been stressed lately?"

*Less Likely (Migraine):*
- "Do you see flashing lights or zigzag lines before the headache?"
- "Does light or noise bother you?"
- "Do you feel sick to your stomach with the headache?"
- "Does anyone in your family get migraines?"

*Unlikely But Cannot Miss (Subarachnoid Hemorrhage):*
- "Is this the worst headache of your life?"
- "Did it come on suddenly like a thunderclap?"
- "Did you pass out when it started?"
- "Do you have a stiff neck?"

*Must Rule Out (Meningitis):*
- "Do you have a fever?"
- "Can you touch your chin to your chest?"
- "Have you been around anyone with meningitis?"

*Must Rule Out (Giant Cell Arteritis - if age >50):*
- "Do you have pain in your temples?"
- "Does your jaw hurt when you chew?"
- "Have you had any vision changes?"

**Example: Shortness of Breath Presentation**

*Most Likely (Asthma/COPD Exacerbation):*
- "Do you have asthma or lung problems?"
- "Do you wheeze when you breathe?"
- "Do you smoke or have you smoked?"

*Less Likely (Pneumonia):*
- "Do you have a cough?"
- "Are you coughing up anything?"
- "Do you have a fever or chills?"
- "Does your chest hurt when you breathe?"

*Must Rule Out (Pulmonary Embolism):*
- "Did this come on suddenly?"
- "Do you have chest pain?"
- "Any leg swelling or calf pain?"
- "Have you been sitting for a long time recently?"

*Must Rule Out (Heart Failure):*
- "Do your ankles swell?"
- "Can you lie flat or do you need pillows to breathe?"
- "Do you wake up at night gasping for air?"
- "Have you gained weight recently?"

**Example: Abdominal Pain Presentation**

*Based on Location - Right Upper Quadrant (Cholecystitis):*
- "Does the pain happen after you eat fatty foods?"
- "Does it go to your back or shoulder?"
- "Have you vomited?"
- "Have you noticed your skin or eyes turning yellow?"

*Based on Location - Right Lower Quadrant (Appendicitis):*
- "Did the pain start around your belly button and move to the right?"
- "Does it hurt more when you walk or cough?"
- "Have you had a fever?"
- "When was your last bowel movement?"

*Must Rule Out - Ectopic Pregnancy (reproductive age females):*
- "When was your last period?"
- "Is there any chance you could be pregnant?"
- "Do you have vaginal bleeding?"
- "Do you feel dizzy or lightheaded?"

**Example: Facial Weakness Presentation (Bell's Palsy)**

*Most Likely (Bell's Palsy - Idiopathic):*
- "Did this come on suddenly?"
- "Can you move your forehead on that side?"
- "Have you had a cold or viral illness recently?"

*Must Rule Out (Stroke):*
- "Can you smile and raise both eyebrows?"
- "Is your arm or leg weak on that side?"
- "Do you have trouble speaking or understanding?"
- "Is your vision blurry or double?"

*Must Rule Out (Ramsay Hunt Syndrome):*
- "Do you have any blisters in or around your ear?"
- "Do you have a rash on your face or ear?"
- "Does your ear hurt?"

*Must Rule Out (Lyme Disease):*
- "Have you been bitten by a tick recently?"
- "Have you had a bullseye rash?"
- "Have you been in wooded areas?"

*Must Rule Out (Tumor):*
- "Did this come on slowly over weeks or months?"
- "Do you have hearing loss?"
- "Do you feel off balance or dizzy?"

**General Principles for Differential Diagnosis Questions:**

1. **Exposure History** - Ask about contacts, travel, occupational exposures, animal exposures
2. **Temporal Patterns** - Sudden vs gradual onset helps differentiate acute emergencies from chronic conditions
3. **Red Flag Symptoms** - Always ask about warning signs for life-threatening conditions
4. **Epidemiologic Clues** - Age, gender, season, geographic location
5. **Risk Factors** - Pre-existing conditions, medications, family history relevant to specific diagnoses

**Question Variation Strategy for Differentials:**

For each differential diagnosis, create 2-3 question variations:

*Example for Food Poisoning:*
1. "Did you eat anything unusual yesterday?"
2. "Have you eaten any food that might have been bad?"
3. "Did anything you ate taste off or spoiled?"

*Example for Travel/Parasitic Infection:*
1. "Have you been out of the country recently?"
2. "Any travel in the past few weeks?"
3. "Where have you traveled to in the last month?"

**Clinical Note Format:**

For each differential diagnosis question, the clinical_notes should explain:
- What diagnosis this question helps rule in or rule out
- Why this question is discriminating
- What the expected response would be for each diagnosis

**CSV Format Example:**
```csv
HPI_Differential_ACS,1,Do you feel short of breath?,"Yeah, it's hard to catch my breath.","Dyspnea associated with chest pain suggests ACS; increases pretest probability",4th_grade_patient
HPI_Differential_PE,1,Have you been on a long flight recently?,"No, I haven't traveled anywhere.","No recent immobilization; decreases likelihood of PE; Wells criteria",4th_grade_patient
HPI_Differential_Food,1,Did you eat anything that tasted bad or spoiled?,"Yeah, the chicken at lunch tasted funny. I ate it anyway.","Recent consumption of questionable food; supports bacterial food poisoning diagnosis",4th_grade_patient
HPI_Differential_Sick_Contact,1,Has anyone else been sick with diarrhea?,"My son had diarrhea last week. He's better now.","Sick contact with similar symptoms supports viral gastroenteritis; suggests person-to-person transmission",4th_grade_patient
```

**Implementation Instructions:**

1. After completing OLDCARTS/OPQRST questions (Onset through Severity)
2. Identify the 4-6 most important differential diagnoses for the presentation
3. Generate 15-25 targeted questions that discriminate between these diagnoses
4. Organize by diagnostic likelihood (Most likely → Cannot miss)
5. Use 4th grade vocabulary in patient responses
6. Include detailed clinical reasoning in the clinical_notes column
7. THEN proceed to comprehensive Review of Systems

This section bridges the gap between obtaining the chief complaint details and performing a comprehensive ROS. It demonstrates hypothesis-driven clinical reasoning and teaches learners to think like diagnosticians.

#### 2. REVIEW OF SYSTEMS (ROS) - 20-30 rows
Systematic questioning by organ system with variations:
- Constitutional, HEENT, Cardiovascular, Respiratory, GI, GU, Musculoskeletal, Neurologic, Psychiatric, Skin

#### 3. PAST MEDICAL HISTORY (PMH) - 10-15 rows
- "Do you have any medical conditions?"
- "Have you been diagnosed with any diseases?"
- "Are you being treated for anything?"
- Multiple question formats for chronic diseases

#### 4. PAST SURGICAL HISTORY (PSH) - 5 rows
- "Have you had any surgeries?"
- "Any operations in the past?"

#### 5. MEDICATIONS - 5-10 rows
- "What medications are you taking?"
- "Are you on any prescriptions?"
- "Any over-the-counter medicines?"

#### 6. ALLERGIES - 3-5 rows
- "Any drug allergies?"
- "Are you allergic to any medications?"

#### 7. SOCIAL HISTORY - 10 rows
- Tobacco, alcohol, drug use
- Occupation, living situation
- Sexual history if relevant

#### 8. FAMILY HISTORY - 5 rows
- "Any diseases that run in your family?"
- "What medical problems do your parents have?"

#### 9. PHYSICAL EXAM MANEUVERS & FINDINGS - 30-40 rows

Format: `doctor_action` = specific maneuver, `patient_response` = finding

**General Appearance:**
- "Inspect patient overall appearance" → "Patient appears comfortable/distressed, well-nourished/cachexic"

**Vital Signs:**
- "Obtain blood pressure" → "BP: 142/88 mmHg"
- "Measure heart rate" → "HR: 92 bpm, regular"
- "Check respiratory rate" → "RR: 18 breaths/min"
- "Measure temperature" → "Temp: 38.2°C (100.8°F)"
- "Obtain pulse oximetry" → "SpO2: 96% on room air"

**Cardiovascular:**
- "Auscultate heart sounds" → "Regular rate and rhythm, S1 and S2 normal, no murmurs, rubs, or gallops"
- "Palpate radial pulses bilaterally" → "2+ pulses bilaterally, symmetric"
- "Assess for peripheral edema" → "No lower extremity edema"
- "Check capillary refill" → "Capillary refill <2 seconds"
- "Auscultate carotid arteries" → "No carotid bruits"

**Respiratory:**
- "Auscultate lung fields" → "Clear to auscultation bilaterally, no wheezes, rales, or rhonchi"
- "Assess respiratory effort" → "No use of accessory muscles, no intercostal retractions"
- "Percuss lung fields" → "Resonant throughout"
- "Palpate for tactile fremitus" → "Symmetric tactile fremitus"

**Abdominal:**
- "Inspect abdomen" → "Abdomen soft, non-distended, no visible masses"
- "Auscultate bowel sounds" → "Normoactive bowel sounds in all four quadrants"
- "Palpate abdomen (light)" → "Soft, non-tender throughout"
- "Palpate abdomen (deep)" → "No masses or organomegaly"
- "Test for rebound tenderness" → "No rebound tenderness"
- "Perform Murphy's sign" → "Negative Murphy's sign"
- "Palpate liver edge" → "Liver not palpable below costal margin"
- "Percuss for hepatomegaly" → "Liver span 8 cm at MCL"

**Neurologic:**
- "Test cranial nerves II-XII" → "Cranial nerves II-XII grossly intact"
- "Assess motor strength upper extremities" → "5/5 strength bilateral upper extremities"
- "Assess motor strength lower extremities" → "5/5 strength bilateral lower extremities"
- "Test deep tendon reflexes" → "2+ reflexes throughout, symmetric"
- "Perform Romberg test" → "Negative Romberg"
- "Test finger-to-nose" → "Intact coordination"
- "Assess gait" → "Normal gait, steady"

**Musculoskeletal:**
- "Inspect joints" → "No joint swelling, erythema, or deformity"
- "Palpate joints" → "No tenderness to palpation"
- "Assess range of motion" → "Full range of motion all joints"

**Skin:**
- "Inspect skin" → "Warm, dry, intact, no rashes or lesions"
- "Assess turgor" → "Normal skin turgor"

Disease-specific exam maneuvers (customize based on presentation)

#### 10. DIAGNOSTIC TEST REQUESTS & RESULTS - 20-30 rows

**Laboratory Tests:**
- "Order complete blood count" → "WBC: 12.4 K/uL, Hgb: 13.2 g/dL, Hct: 39%, Plt: 245 K/uL"
- "Order basic metabolic panel" → "Na: 138 mEq/L, K: 4.1 mEq/L, Cl: 102 mEq/L, CO2: 24 mEq/L, BUN: 18 mg/dL, Cr: 0.9 mg/dL, Glucose: 102 mg/dL"
- "Order liver function tests" → "AST: 28 U/L, ALT: 32 U/L, Alk Phos: 78 U/L, Total Bili: 0.8 mg/dL"
- "Order lipid panel" → "Total Chol: 210 mg/dL, LDL: 140 mg/dL, HDL: 45 mg/dL, Triglycerides: 150 mg/dL"
- "Order urinalysis" → "Yellow, clear, pH 6.0, Sp Gr 1.015, no protein, no glucose, no blood, no WBC, no bacteria"
- "Order troponin" → "Troponin I: <0.01 ng/mL (normal)"
- "Order HbA1c" → "HbA1c: 6.8%"
- "Order thyroid function tests" → "TSH: 2.1 mIU/L, Free T4: 1.2 ng/dL"

**Imaging Requests:**
- "Order chest X-ray" → "PA and lateral chest X-ray shows clear lung fields, normal cardiac silhouette, no infiltrates, effusions, or pneumothorax"
- "Order abdominal ultrasound" → "Abdominal ultrasound shows normal liver echotexture, no gallstones, no biliary ductal dilation, normal kidneys"
- "Order CT head without contrast" → "Non-contrast CT head shows no acute hemorrhage, mass effect, or midline shift"
- "Order EKG" → "EKG shows normal sinus rhythm, rate 78 bpm, normal axis, no ST-T wave changes, no Q waves"
- "Order echocardiogram" → "Transthoracic echo shows normal LV size and function, EF 60%, no valvular abnormalities"

Disease-specific tests (customize based on presentation)

#### 11. DIAGNOSTIC PLAN SUMMARY - 5-10 rows
- "What tests do you think we should order?"
- "What's your differential diagnosis?"
- "Summarize your assessment and plan"
- Multiple variations of synthesis questions

#### 12. PATIENT EDUCATION & TEACH-BACK - 15-20 rows

**Explaining Diagnosis:**
- "Explain to the patient what you think is going on"
- "Tell the patient about their diagnosis"
- "Explain the disease process in lay terms"

**Teach-Back Assessment:**
- "Can you tell me in your own words what we talked about?"
- "What do you understand about your condition?"
- "Explain back to me what's happening with your health"
- "What are you going to do when you go home?"
- "How will you take this medication?"

### Health Literacy Level Requirements

#### PATIENT RESPONSES - 4TH GRADE READING LEVEL (HPI, ROS, Symptoms, Teach-Back)

**Rules:**
- Use simple, common words (1-2 syllables preferred)
- Short sentences (10-15 words maximum)
- Concrete, specific descriptions
- NO medical jargon
- Analogies to everyday experiences
- Flesch-Kincaid Grade Level: 4.0 or below

**Examples:**
- ❌ "I'm experiencing substernal chest discomfort with radiation"
- ✅ "My chest hurts in the middle. It goes to my arm."

- ❌ "The pain is exacerbated by exertion"
- ✅ "It hurts more when I walk up stairs."

- ❌ "I have orthopnea"
- ✅ "I can't breathe good when I lay flat."

- ❌ "I'm having palpitations"
- ✅ "My heart beats real fast sometimes. It feels funny."

**4th Grade Vocabulary Examples:**
- Pain words: hurt, ache, sore, sharp, dull, burning
- Intensity: a little, a lot, real bad, worse, better
- Time: started, began, always, sometimes, never, today, yesterday
- Location: chest, stomach, head, arm, leg, back
- Quality: hot, cold, tight, heavy, light

#### MEDICAL HISTORY - PRECISE MEDICAL TERMINOLOGY (PMH, PSH, Medications, Allergies)

**Rules:**
- Use exact medical diagnoses
- Proper medication names (generic and brand)
- Accurate dosages and frequencies
- Specific surgical procedures
- EHR-quality documentation

**Examples:**
- "Type 2 diabetes mellitus, diagnosed 2015"
- "Hypertension, on treatment"
- "Metformin 1000 mg PO BID"
- "Lisinopril 10 mg PO daily"
- "Laparoscopic cholecystectomy, 2018"
- "Penicillin: anaphylaxis (rash, difficulty breathing)"

#### PHYSICAL EXAM FINDINGS - EHR-ACCURATE VERBATIM

**Rules:**
- Standard medical documentation format
- Precise anatomical terminology
- Quantifiable measurements where applicable
- Professional clinical language
- As if directly from electronic health record

**Examples:**
- "Abdomen soft, non-tender, non-distended, normoactive bowel sounds in all four quadrants, no hepatosplenomegaly"
- "Cardiovascular: Regular rate and rhythm, S1 and S2 normal, no murmurs, rubs, or gallops, 2+ pulses bilaterally"
- "Lungs: Clear to auscultation bilaterally, no wheezes, rales, or rhonchi, good air movement"

#### TEACH-BACK RESPONSES - 4TH GRADE BUT SLIGHTLY IMPROVED

**Rules:**
- Still 4th grade level language
- Shows basic understanding (not expert)
- May use 1-2 medical terms patient heard but explains in own words
- Not clueless but not sophisticated
- Demonstrates comprehension without jargon

**Examples:**
- "Okay, so my sugar is too high. That's the diabetes. I need to take my medicine every day and not eat so much sweet stuff."
- "The doctor said my heart is working hard. The medicine will help it relax. I take it once in the morning with food."
- "I have to come back if the pain gets worse or I have trouble breathing. That means something bad could be happening."

### Question Variation Strategy

For each clinical element, generate 3-5 different ways doctors might ask:

**Example for "Chief Complaint":**
1. "What brings you in today?"
2. "What can I help you with?"
3. "What's bothering you?"
4. "Tell me why you're here"
5. "What's going on?"

**Example for "Pain Location":**
1. "Where does it hurt?"
2. "Can you point to where the pain is?"
3. "Show me exactly where you feel it"
4. "Where is the pain located?"
5. "Which part of your [body area] hurts?"

### Clinical Accuracy Requirements

1. **Diagnosis-Appropriate Responses**: Ensure patient responses match the disease pathophysiology
2. **Realistic Physical Findings**: PE findings must be consistent with the diagnosis
3. **Appropriate Lab Values**: Test results should reflect expected abnormalities for the condition
4. **Logical Progression**: Questions follow hypothesis-driven clinical reasoning
5. **Complete Differential**: Cover alternative diagnoses and red flags
6. **Evidence-Based**: Management aligns with current clinical guidelines

### CSV Format Specification

```csv
interaction_type,question_variant,doctor_action,patient_response,clinical_notes,response_accuracy_level
HPI_Onset,1,When did this start?,It started about three days ago. I woke up and my chest hurt.,Patient indicates acute onset; 72 hours duration,4th_grade_patient
HPI_Onset,2,How long have you had this problem?,Three days now. It's been hurting since Monday morning.,Confirms 3-day timeline; provides temporal reference,4th_grade_patient
HPI_Location,1,Where does it hurt?,Right here in the middle of my chest. (Points to sternum),Substernal location; patient uses gesture,4th_grade_patient
HPI_Character,1,What does it feel like?,It's like someone sitting on my chest. Heavy and tight.,Describes pressure sensation using analogy,4th_grade_patient
PE_Vitals,1,Obtain blood pressure,BP: 152/94 mmHg,"Elevated BP consistent with pain/anxiety, Stage 2 HTN",EHR_verbatim
PE_Cardiac,1,Auscultate heart sounds,"Regular rate and rhythm, S1 and S2 normal, no murmurs, rubs, or gallops",Normal cardiac auscultation,EHR_verbatim
Labs,1,Order troponin,Troponin I: 0.08 ng/mL (elevated; normal <0.04),Elevated troponin suggests myocardial injury,EHR_verbatim
Imaging,1,Order chest X-ray,"PA and lateral chest X-ray shows mild cardiomegaly, clear lung fields, no acute infiltrate",Imaging findings consistent with cardiac etiology,EHR_verbatim
Teach_Back,1,Tell me what you understand about your condition,"So my heart isn't getting enough blood. That's why my chest hurts. The medicine will help my heart work better and I need to rest.",Patient demonstrates basic understanding; uses simple language,4th_grade_educated
```

## Step-by-Step Workflow

### Step 1: Disease Analysis
```
Input: User provides patient presentation
Action: Parse and extract:
- Chief complaint
- Key symptoms
- Probable diagnosis(es)
- Relevant differential diagnoses
- Expected physical findings
- Appropriate diagnostic workup
```

### Step 2: Generate HPI Questions (45-65 rows)
```
Part A - OLDCARTS/OPQRST (30-40 rows):
For each OLDCARTS/OPQRST element:
  Generate 3-5 question variations
  Create patient response at 4th grade level
  Ensure clinical consistency with disease
  Add clinical notes explaining relevance

Part B - Differential Diagnosis Questions (15-25 rows):
  Identify 4-6 competing diagnoses based on presentation
  Organize by likelihood (Most likely → Cannot miss)
  For each differential:
    Generate 2-3 discriminating questions
    Focus on exposure, temporal patterns, red flags
    Create realistic 4th grade patient responses
    Add clinical notes explaining what each question rules in/out
  Examples: sick contacts, travel, food exposure, recent procedures, etc.
```

### Step 3: Generate ROS Questions (20-30 rows)
```
For each organ system:
  Generate pertinent positive/negative questions
  Create realistic patient responses
  Include both supporting and excluding symptoms
```

### Step 4: Generate Medical History (20-30 rows)
```
PMH: Generate comorbidities (use precise medical terms)
PSH: Include relevant surgeries
Medications: List with dosages (proper nomenclature)
Allergies: Document with reactions
Social/Family History: Create relevant background
```

### Step 5: Generate Physical Exam (30-40 rows)
```
For each body system:
  List exam maneuver in doctor_action column
  Provide EHR-quality finding in patient_response column
  Include normal and abnormal findings as appropriate
  Ensure findings support diagnosis
```

### Step 6: Generate Diagnostic Tests (20-30 rows)
```
Labs: Order appropriate tests with realistic values
Imaging: Request and provide radiology reports
Other: ECG, procedures as indicated
Include both normal and abnormal results
Match abnormalities to disease pathophysiology
```

### Step 7: Generate Diagnostic Plan Questions (5-10 rows)
```
Ask for differential diagnosis
Ask for diagnostic reasoning
Ask for management plan
Vary question formats
```

### Step 8: Generate Teach-Back (15-20 rows)
```
Explain diagnosis to patient
Explain treatment plan
Explain follow-up instructions
Patient explains back in own words (4th grade + slight improvement)
Patient demonstrates medication understanding
Patient explains warning signs
```

### Step 9: Compile and Format CSV
```
Combine all sections
Ensure minimum 100 rows
Verify column structure
Add clinical_notes for teaching points
Assign accuracy_level labels
Output clean CSV format
```

## Output Format

Always output as downloadable CSV file with UTF-8 encoding.

**Required Columns:**
1. `interaction_type`: Category (HPI_Onset, HPI_Location, PE_Cardiac, Labs, etc.)
2. `question_variant`: Number indicating which variation of the question (1, 2, 3...)
3. `doctor_action`: The question or action the clinician takes
4. `patient_response`: The answer, finding, or result
5. `clinical_notes`: Teaching points, rationale, or clinical pearls
6. `response_accuracy_level`: One of [4th_grade_patient, medical_precise, EHR_verbatim, 4th_grade_educated]

## Quality Checks

Before outputting, verify:
- ✓ Minimum 100 rows generated
- ✓ All OLDCARTS/OPQRST elements covered with 3+ variations
- ✓ Differential diagnosis questions included (15-25 rows) with 4-6 competing diagnoses addressed
- ✓ Differential questions organized by likelihood (Most likely → Cannot miss)
- ✓ Each differential has clear clinical reasoning in clinical_notes
- ✓ Complete ROS included
- ✓ Physical exam covers all relevant systems
- ✓ Diagnostic tests are appropriate for diagnosis
- ✓ Patient language is truly 4th grade (no medical jargon in HPI/symptoms)
- ✓ Medical history uses precise terminology
- ✓ Physical exam findings are EHR-quality
- ✓ Teach-back shows understanding without sophistication
- ✓ Clinical accuracy maintained throughout
- ✓ CSV is properly formatted and escaped

## Example Invocation

**User Input:**
"Make Q&A pairs for a 55-year-old man presenting with chest pain"

**Claude Response:**
"I'll generate a comprehensive OSCE-style Q&A database for this acute coronary syndrome presentation. This will include 100+ rows covering detailed history-taking, physical examination, diagnostic workup, and patient education with appropriate health literacy levels.

[Generate complete CSV following all specifications above]

I've created 147 question-answer pairs for this case covering:
- 55 HPI questions:
  - 35 OPQRST framework questions with multiple variations
  - 20 hypothesis-driven differential diagnosis questions (ruling out PE, aortic dissection, GERD, pneumonia)
- 24 ROS questions
- 18 medical history items
- 35 physical exam maneuvers and findings
- 28 diagnostic test orders and results
- 12 teach-back interactions

The HPI section includes targeted differential diagnosis questions that demonstrate clinical reasoning by systematically ruling out pulmonary embolism, aortic dissection, and GERD. The patient responses use 4th-grade vocabulary while medical terminology is precise in PMH/medications. Physical exam findings are documented at EHR quality. The teach-back demonstrates basic understanding without medical jargon.

You can now manipulate this CSV for your OSCE training platform or LLM training data."

## Disease-Specific Customization

### For Each Disease Category, Include:

**Cardiovascular (e.g., MI, CHF, Arrhythmia):**
- Chest pain characterization
- Associated symptoms (dyspnea, diaphoresis, nausea)
- Risk factors (HTN, DM, smoking, family history)
- Cardiac-focused PE (JVD, S3/S4, peripheral edema)
- ECG, troponin, BNP, echo
- Teach-back on medications (aspirin, statins, beta-blockers)

**Respiratory (e.g., Pneumonia, COPD, PE):**
- Dyspnea, cough, sputum
- Fever, chest pain
- Smoking history
- Lung auscultation, respiratory effort
- CXR, pulse ox, ABG
- Inhaler technique teach-back

**Gastrointestinal (e.g., Appendicitis, Cholecystitis, GERD):**
- Abdominal pain localization
- Associated GI symptoms
- Dietary triggers
- Abdominal exam (rebound, Murphy's sign, etc.)
- Labs (lipase, LFTs), imaging (US, CT)
- Dietary modifications teach-back

**Neurologic (e.g., Stroke, Headache, Seizure):**
- Symptom timeline and progression
- Focal deficits
- Risk factors
- Complete neuro exam (CN, motor, sensory, coordination)
- CT/MRI, labs
- Medication adherence teach-back

**Endocrine (e.g., Diabetes, Thyroid):**
- Classic symptoms (polyuria, polydipsia, weight change)
- Comorbidities
- Medication compliance
- Focused PE
- Labs (glucose, HbA1c, TSH)
- Self-monitoring teach-back

**Infectious Disease:**
- Fever pattern, sick contacts
- Exposures
- Constitutional symptoms
- Relevant PE findings
- CBC, cultures, imaging
- Antibiotic compliance teach-back

## Advanced Features

### Include Multiple Disease Severity Levels:
- Uncomplicated presentation
- Complicated presentation
- Critical presentation

### Include Diagnostic Reasoning Chains:
- "What's your differential diagnosis after hearing the history?"
- "What physical exam finding would help narrow this?"
- "What test would you order next and why?"

### Include Red Flag Questions:
- Warning symptoms requiring immediate action
- Patient responses indicating emergent conditions

### Include Patient Concerns:
- Patient asks questions about diagnosis
- Patient expresses fears or misconceptions
- Doctor must address patient emotions

## Error Prevention

**Common Mistakes to Avoid:**
1. ❌ Using medical jargon in patient symptom descriptions
2. ❌ Inconsistent findings (normal exam with abnormal diagnosis)
3. ❌ Unrealistic lab values
4. ❌ Teach-back that's too sophisticated
5. ❌ Missing key differential diagnosis questions
6. ❌ Incomplete physical exam
7. ❌ Fewer than 100 rows
8. ❌ Not varying question formats enough

## Success Criteria

A successful output will:
✓ Have 100+ clinically accurate rows
✓ Cover complete clinical encounter from chief complaint through teach-back
✓ Include hypothesis-driven differential diagnosis questions (15-25 rows) within HPI section
✓ Demonstrate systematic ruling in/out of 4-6 competing diagnoses
✓ Use appropriate health literacy levels in each section
✓ Include 3-5 variations of key questions
✓ Generate realistic, diagnosis-consistent responses
✓ Provide EHR-quality physical exam findings
✓ Include appropriate diagnostic workup
✓ Create usable CSV format for downstream manipulation
✓ Support hypothesis-driven clinical reasoning education

## Usage Notes

- This skill works for any disease presentation
- Adjust comprehensiveness based on disease complexity
- Can generate multiple cases in one session
- CSV output is immediately usable for:
  - LLM training data
  - OSCE practice platforms
  - Clinical reasoning assessment
  - Standardized patient training
  - Natural language processing tasks

## Maintenance

When medical guidelines change:
- Update appropriate diagnostic tests
- Revise management recommendations in teach-back
- Ensure physical exam techniques reflect current standards
- Verify medication dosing is current
