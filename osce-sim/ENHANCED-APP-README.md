# Enhanced OSCE App with Clinical Suggestions

## 🎉 New Feature Added!

The enhanced version of the OSCE app now includes **real-time clinical suggestions** to help physicians conduct more effective patient interviews.

## ✨ What's New

### 1. **Intelligent Clinical Suggestions**
After each patient response, the app provides:
- 💡 **Recommended Follow-up Questions** - Context-aware questions based on what the patient said
- 📚 **Clinical Pearls** - Educational notes and diagnostic considerations
- 🚨 **Red Flag Alerts** - Important warnings for critical symptoms

### 2. **Smart Keyword Matching**
The system analyzes your questions and provides relevant suggestions for:
- Chief complaints and opening questions
- Timing/onset questions
- Facial symptoms and physical exam
- Pain assessment
- Past medical history
- Medications and allergies
- Red flag screening (stroke vs. Bell's Palsy)

### 3. **Enhanced UI**
- Two-column layout: Patient interview + Quick reference guide
- Cleaner interface with better organization
- Clinical pearls sidebar

## 🌐 Access the Apps

### Original App (Simple)
**URL:** http://localhost:7860
- Basic patient interview
- Semantic caching
- Fast responses

### Enhanced App (With Clinical Suggestions)
**URL:** http://localhost:7861
- Everything from the original app PLUS:
- Real-time clinical suggestions
- Follow-up question recommendations
- Educational clinical pearls
- Red flag screening guidance

## 📋 Example Flow

**You ask:** "What brings you in today?"

**Patient responds:** "My face feels weak on the left side..."

**System suggests:**
- **Follow-up Questions:**
  - When did this start?
  - Did it come on suddenly or gradually?
  - Have you noticed anything else unusual?

- **Clinical Pearls:**
  - Establish onset and duration
  - Screen for red flags (trauma, stroke symptoms)
  - Assess progression pattern

## 🎯 Clinical Categories

The system provides specialized suggestions for:

1. **Chief Complaint** - Opening questions and initial assessment
2. **Onset/Timing** - Distinguishing acute vs. gradual onset
3. **Facial Symptoms** - Upper vs. lower face involvement (central vs. peripheral)
4. **Pain** - Location, severity, timing
5. **Physical Exam** - Systematic cranial nerve assessment
6. **Past Medical History** - Risk factors and comorbidities
7. **Medications** - Current medications and allergies
8. **Red Flags** - Stroke screening and differential diagnosis

## 🚨 Key Clinical Pearls Included

- **Bell's Palsy vs. Stroke:**
  - Upper AND lower face = Peripheral (Bell's Palsy)
  - Lower face only = Central (Stroke)

- **Red Flags:**
  - Other neurological deficits = Consider stroke
  - Limb weakness + facial weakness = Central lesion
  - Isolated facial palsy = Likely peripheral

- **Treatment Reminders:**
  - Steroids are first-line for Bell's Palsy
  - Eye protection critical if can't close eye
  - Consider antivirals (controversial)

## 📁 Files

- `app.py` - Original simple app
- `app_enhanced.py` - Enhanced app with clinical suggestions
- `run_app.py` - Launcher for original app (port 7860)
- `run_enhanced.py` - Launcher for enhanced app (port 7861)

## 🔧 Running the Apps

### Original App:
```bash
cd Semantic_Search/socratic_ai
python run_app.py
```
Visit: http://localhost:7860

### Enhanced App:
```bash
cd Semantic_Search/socratic_ai
python run_enhanced.py
```
Visit: http://localhost:7861

## 💡 Tips for Using the Enhanced App

1. **Ask open-ended questions** - The system recognizes question patterns
2. **Pay attention to suggestions** - They're context-aware and clinically relevant
3. **Use the quick reference** - Right sidebar has Bell's Palsy key points
4. **Screen for red flags** - System highlights stroke warning signs
5. **Systematic approach** - Follow suggested follow-up questions

## 🔒 Privacy Note

**This enhanced app is LOCAL ONLY** - no data is being uploaded to GitHub or any external service unless you explicitly push it.

## 🎓 Educational Value

This tool is designed to help medical students and residents:
- Practice systematic patient interviews
- Learn differential diagnosis thinking
- Recognize red flag symptoms
- Develop efficient questioning techniques
- Understand Bell's Palsy clinical presentation

---

**Both apps are now running!** Try them both and see which style you prefer.
