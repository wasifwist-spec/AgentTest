import os
import time
import json
import pandas as pd
import redis
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.utils.vectorize import HFTextVectorizer
from redisvl.extensions.cache.embeddings import EmbeddingsCache
from collections import defaultdict
from datetime import datetime

# --- Configuration ---
# Load .env from parent directory (Semantic_Search folder)
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(env_path)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CSV_PATH = os.path.join(os.path.dirname(__file__), "../bells_palsy_case.csv")
ANALYTICS_FILE = os.path.join(os.path.dirname(__file__), "user_analytics.json")

# --- Initialization ---
print("🚀 Starting Socratic AI OSCE Agent (with Clinical Analytics)...")

# 1. Connect to Redis
try:
    redis_client = redis.Redis.from_url(REDIS_URL)
    redis_client.ping()
    print("✅ Redis is running and accessible")
except redis.ConnectionError:
    print("❌ Cannot connect to Redis. Ensure Docker container is running.")
    raise

# 2. Initialize OpenAI Client
if OPENAI_API_KEY:
    llm_client = OpenAI(api_key=OPENAI_API_KEY)
    print("✅ OpenAI Client initialized")
else:
    llm_client = None
    print("⚠️ OPENAI_API_KEY not found. LLM fallback will be disabled.")

# 3. Initialize Cache
print("⚙️ Initializing Semantic Cache...")
vectorizer = HFTextVectorizer(
    model="redis/langcache-embed-v1",
    cache=EmbeddingsCache(redis_client=redis_client, ttl=3600)
)

cache = SemanticCache(
    name="osce-cache-analytics",
    vectorizer=vectorizer,
    redis_client=redis_client,
    distance_threshold=0.2
)

# 4. Load Data & Build Context
print(f"📂 Loading case data from {CSV_PATH}...")
patient_context = ""
df = None
try:
    df = pd.read_csv(CSV_PATH)
    print(f"   Loaded {len(df)} records.")

    # Helper to get text from specific interaction types
    def get_section_text(interaction_type):
        rows = df[df['interaction_type'].astype(str).str.startswith(interaction_type)]
        text = ""
        for _, row in rows.iterrows():
            text += f"- {row['clinical_notes']} (Patient says: \"{row['patient_response']}\")\n"
        return text

    patient_context = f"""
    You are a patient in a clinical exam.
    Your name is Mr. Smith (implied). You are a 48-year-old male.

    Here is your case history. Use this to answer the doctor's questions accurately.
    If the doctor asks something not explicitly here, infer a reasonable answer consistent with Bell's Palsy.

    CHIEF COMPLAINT:
    {get_section_text('Chief_Complaint')}

    HISTORY OF PRESENT ILLNESS (HPI):
    {get_section_text('HPI')}

    PAST MEDICAL HISTORY (PMH):
    {get_section_text('PMH')}

    MEDICATIONS & ALLERGIES:
    {get_section_text('Medications')}
    {get_section_text('Allergies')}

    SOCIAL & FAMILY HISTORY:
    {get_section_text('Social_History')}
    {get_section_text('Family_History')}

    REVIEW OF SYSTEMS (ROS):
    {get_section_text('ROS')}

    PHYSICAL EXAM FINDINGS (If doctor asks to examine you):
    {get_section_text('PE')}

    Keep your responses conversational and in character (4th grade reading level for the patient).
    """

    print("🧠 Priming cache...")
    start_time = time.time()
    for _, row in df.iterrows():
        cache.store(
            prompt=row['doctor_action'],
            response=row['patient_response']
        )
    duration = time.time() - start_time
    print(f"✅ Cache primed in {duration:.2f} seconds.")

except Exception as e:
    print(f"❌ Error loading data: {e}")
    raise

# --- Analytics System ---
class ClinicalAnalytics:
    def __init__(self, analytics_file, case_df):
        self.analytics_file = analytics_file
        self.case_df = case_df
        self.user_data = self.load_analytics()

        # Define optimal question sequence based on clinical case
        self.optimal_sequence = self._build_optimal_sequence()

    def load_analytics(self):
        """Load user analytics from file."""
        if os.path.exists(self.analytics_file):
            with open(self.analytics_file, 'r') as f:
                return json.load(f)
        return {"sessions": [], "question_frequencies": defaultdict(int), "total_sessions": 0}

    def save_analytics(self):
        """Save analytics to file."""
        with open(self.analytics_file, 'w') as f:
            json.dump(self.user_data, f, indent=2)

    def _build_optimal_sequence(self):
        """Build optimal question sequence based on clinical guidelines."""
        return {
            "phase_1_opening": {
                "optimal_questions": [
                    "What brings you in today?",
                    "Can you tell me what's been going on?",
                    "What seems to be the problem?"
                ],
                "score": 100,
                "category": "Chief Complaint",
                "clinical_importance": "Critical - Establishes presenting complaint"
            },
            "phase_2_onset": {
                "optimal_questions": [
                    "When did this start?",
                    "How long has this been going on?",
                    "When did you first notice this?"
                ],
                "score": 95,
                "category": "Timing/Onset",
                "clinical_importance": "Critical - Differentiates acute stroke from Bell's Palsy"
            },
            "phase_3_progression": {
                "optimal_questions": [
                    "Did it come on suddenly or gradually?",
                    "Has it gotten worse, better, or stayed the same?",
                    "What were you doing when you first noticed it?"
                ],
                "score": 90,
                "category": "Progression",
                "clinical_importance": "High - Sudden onset suggests stroke"
            },
            "phase_4_symptoms": {
                "optimal_questions": [
                    "Can you smile for me?",
                    "Can you close your eyes tight?",
                    "Can you raise your eyebrows?"
                ],
                "score": 95,
                "category": "Physical Exam - Facial",
                "clinical_importance": "Critical - Differentiates central vs peripheral palsy"
            },
            "phase_5_associated": {
                "optimal_questions": [
                    "Do you have any pain?",
                    "Have you had any hearing changes?",
                    "Have you noticed any changes in taste?"
                ],
                "score": 85,
                "category": "Associated Symptoms",
                "clinical_importance": "Moderate - Supports Bell's Palsy diagnosis"
            },
            "phase_6_red_flags": {
                "optimal_questions": [
                    "Have you had any weakness elsewhere?",
                    "Any trouble with speech?",
                    "Any vision changes?",
                    "Any headache or confusion?"
                ],
                "score": 100,
                "category": "Red Flag Screening",
                "clinical_importance": "Critical - Rules out stroke and other serious pathology"
            },
            "phase_7_risk_factors": {
                "optimal_questions": [
                    "Do you have diabetes?",
                    "Have you been sick recently?",
                    "Any history of stroke?",
                    "Do you have high blood pressure?"
                ],
                "score": 75,
                "category": "Risk Factors",
                "clinical_importance": "Moderate - Identifies risk factors and etiology"
            }
        }

    def record_question(self, question, conversation_stage):
        """Record a user's question for analytics."""
        # Normalize question
        question_lower = question.lower().strip()

        # Increment frequency
        if "question_frequencies" not in self.user_data:
            self.user_data["question_frequencies"] = {}

        self.user_data["question_frequencies"][question_lower] = \
            self.user_data["question_frequencies"].get(question_lower, 0) + 1

        self.save_analytics()

    def analyze_question(self, question, conversation_history):
        """
        Analyze how the user's question compares to optimal clinical practice.
        Returns: dict with analysis results
        """
        question_lower = question.lower().strip()
        stage = len([m for m in conversation_history if m.get("role") == "user"])

        # Determine current phase
        current_phase = self._determine_phase(conversation_history)

        # Get optimal questions for this phase
        optimal_data = self.optimal_sequence.get(current_phase, {})
        optimal_questions = optimal_data.get("optimal_questions", [])

        # Calculate similarity to optimal questions
        best_match_score = 0
        best_match_question = None

        for opt_q in optimal_questions:
            similarity = self._calculate_similarity(question_lower, opt_q.lower())
            if similarity > best_match_score:
                best_match_score = similarity
                best_match_question = opt_q

        # Get user statistics
        total_users = max(self.user_data.get("total_sessions", 1), 1)
        question_freq = self.user_data.get("question_frequencies", {}).get(question_lower, 0)
        question_popularity = (question_freq / total_users) * 100 if total_users > 0 else 0

        # Calculate clinical appropriateness score
        appropriateness_score = self._calculate_appropriateness(
            question_lower, current_phase, conversation_history
        )

        # Get statistics on what others asked
        popular_alternatives = self._get_popular_alternatives(current_phase, question_lower)

        return {
            "current_question": question,
            "stage": stage,
            "current_phase": current_phase.replace("_", " ").title(),
            "appropriateness_score": appropriateness_score,
            "optimal_match": best_match_question,
            "match_score": best_match_score * 100,
            "question_popularity": question_popularity,
            "total_users_asked_this": question_freq,
            "optimal_questions": optimal_questions,
            "optimal_score": optimal_data.get("score", 0),
            "clinical_importance": optimal_data.get("clinical_importance", ""),
            "category": optimal_data.get("category", ""),
            "popular_alternatives": popular_alternatives,
            "feedback": self._generate_feedback(appropriateness_score, best_match_score, current_phase)
        }

    def _determine_phase(self, history):
        """Determine current interview phase based on conversation history."""
        if not history or len([m for m in history if m.get("role") == "user"]) == 0:
            return "phase_1_opening"

        # Analyze keywords in history to determine phase
        all_questions = " ".join([m["content"].lower() for m in history if m.get("role") == "user"])

        if len([m for m in history if m.get("role") == "user"]) <= 1:
            return "phase_1_opening"
        elif any(word in all_questions for word in ["when", "start", "began", "how long"]):
            if any(word in all_questions for word in ["sudden", "gradual", "quickly"]):
                return "phase_3_progression"
            return "phase_2_onset"
        elif any(word in all_questions for word in ["smile", "eyes", "close", "raise", "eyebrow"]):
            return "phase_4_symptoms"
        elif any(word in all_questions for word in ["pain", "hearing", "taste", "ear"]):
            return "phase_5_associated"
        elif any(word in all_questions for word in ["weakness", "arm", "leg", "speech", "vision", "headache"]):
            return "phase_6_red_flags"
        elif any(word in all_questions for word in ["diabetes", "sick", "stroke", "pressure", "medical"]):
            return "phase_7_risk_factors"

        return "phase_2_onset"

    def _calculate_similarity(self, str1, str2):
        """Simple similarity calculation."""
        words1 = set(str1.split())
        words2 = set(str2.split())
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        return len(intersection) / len(union) if union else 0

    def _calculate_appropriateness(self, question, phase, history):
        """Calculate clinical appropriateness score (0-100)."""
        base_score = 50

        # Bonus for matching phase
        phase_data = self.optimal_sequence.get(phase, {})
        optimal_questions = [q.lower() for q in phase_data.get("optimal_questions", [])]

        max_similarity = max([self._calculate_similarity(question, opt) for opt in optimal_questions] or [0])

        if max_similarity > 0.7:
            base_score += 40
        elif max_similarity > 0.5:
            base_score += 30
        elif max_similarity > 0.3:
            base_score += 20

        # Bonus for clinical keywords
        clinical_keywords = ["when", "how", "what", "pain", "weakness", "sudden", "gradual"]
        if any(kw in question for kw in clinical_keywords):
            base_score += 10

        return min(base_score, 100)

    def _get_popular_alternatives(self, phase, exclude_question):
        """Get what other users commonly asked in this phase."""
        # Mock data for now - in real implementation, filter by phase
        all_questions = self.user_data.get("question_frequencies", {})
        sorted_questions = sorted(all_questions.items(), key=lambda x: x[1], reverse=True)

        alternatives = []
        for q, freq in sorted_questions[:5]:
            if q != exclude_question:
                total = max(self.user_data.get("total_sessions", 1), 1)
                percentage = (freq / total) * 100
                alternatives.append({
                    "question": q,
                    "frequency": freq,
                    "percentage": percentage
                })

        return alternatives[:3]

    def _generate_feedback(self, appropriateness, match_score, phase):
        """Generate feedback message."""
        if appropriateness >= 90:
            return "🌟 Excellent question! This is highly clinically appropriate."
        elif appropriateness >= 75:
            return "✅ Good question. This is clinically appropriate."
        elif appropriateness >= 60:
            return "👍 Acceptable question, but consider the optimal alternatives."
        else:
            return "💡 Consider asking more focused clinical questions for this phase."

# Initialize analytics
analytics = ClinicalAnalytics(ANALYTICS_FILE, df)

# Update total sessions on startup
analytics.user_data["total_sessions"] = analytics.user_data.get("total_sessions", 0) + 1
analytics.save_analytics()

# --- Clinical Suggestions (same as before) ---
CLINICAL_SUGGESTIONS = {
    # [Previous clinical suggestions dictionary - keeping it the same]
    "chief_complaint": {
        "keywords": ["brings you", "why are you here", "what's wrong", "what happened", "can i help"],
        "follow_up": [
            "When did this start?",
            "Have you noticed anything else unusual?",
            "Has this happened before?",
            "Is it getting better or worse?"
        ],
        "clinical_notes": [
            "Establish onset and duration",
            "Screen for red flags (trauma, stroke symptoms)",
            "Assess progression pattern"
        ]
    },
    "onset": {
        "keywords": ["when did", "how long", "started", "began"],
        "follow_up": [
            "Did it come on suddenly or gradually?",
            "What were you doing when you first noticed it?",
            "Was there any trauma or injury?",
            "Have you been sick recently?"
        ],
        "clinical_notes": [
            "Sudden onset suggests stroke vs. gradual for Bell's Palsy",
            "Recent viral illness supports Bell's Palsy",
            "Trauma history important for differential"
        ]
    },
    "facial_symptoms": {
        "keywords": ["face", "smile", "eye", "mouth", "droop", "weak"],
        "follow_up": [
            "Can you close your eye completely?",
            "Can you raise your eyebrows?",
            "Have you noticed any changes in taste?",
            "Do you have any ear pain or hearing changes?"
        ],
        "clinical_notes": [
            "Upper AND lower face involvement = peripheral (Bell's)",
            "Lower face only = central (stroke)",
            "Assess House-Brackmann grade",
            "Check for hyperacusis (nerve involvement)"
        ]
    }
}

def get_clinical_suggestions(doctor_question, patient_response, conversation_history):
    """Generate follow-up questions and notes."""
    question_lower = doctor_question.lower()

    matched_suggestions = []
    for category, data in CLINICAL_SUGGESTIONS.items():
        if any(keyword in question_lower for keyword in data["keywords"]):
            matched_suggestions.append(data)

    if not matched_suggestions:
        matched_suggestions = [{
            "follow_up": [
                "Can you tell me more about that?",
                "When did you first notice this?",
                "Is there anything else you'd like to share?"
            ],
            "clinical_notes": [
                "Continue systematic history taking",
                "Maintain open-ended questioning"
            ]
        }]

    follow_up_questions = []
    for suggestion in matched_suggestions[:2]:
        for q in suggestion["follow_up"][:3]:
            if q not in follow_up_questions:
                follow_up_questions.append(q)

    notes_text = "**Clinical Pearls & Considerations:**\n"
    for suggestion in matched_suggestions[:2]:
        for note in suggestion["clinical_notes"][:3]:
            notes_text += f"- {note}\n"

    return follow_up_questions, notes_text

# --- Interaction Logic ---
def respond(message, history, suggestions_state):
    """Enhanced response with analytics."""
    if not message:
        return history, [], "", ""

    print(f"👨‍⚕️ Doctor: {message}")

    # Record question for analytics
    stage = len([m for m in history if m.get("role") == "user"])
    analytics.record_question(message, stage)

    # Get clinical analysis
    analysis = analytics.analyze_question(message, history)

    # 1. Check Cache
    start = time.time()
    results = cache.check(message, num_results=1)
    latency = (time.time() - start) * 1000

    patient_response = ""

    if results:
        patient_response = results[0]['response']
        distance = results[0]['vector_distance']
        print(f"   (⚡ Hit: {latency:.2f}ms, Dist: {distance:.4f})")
        base_response = f"{patient_response}\n\n*(⚡ Cache Hit: {latency:.2f}ms)*"
    else:
        print(f"   (❌ Miss: {latency:.2f}ms) -> Calling LLM...")

        if not llm_client:
            base_response = "... (I don't understand, and no AI brain is connected.) \n\n*(❌ Cache Miss & No API Key)*"
            patient_response = base_response
        else:
            try:
                start_llm = time.time()
                completion = llm_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": patient_context},
                        {"role": "user", "content": message}
                    ],
                    temperature=0.7
                )
                patient_response = completion.choices[0].message.content
                llm_latency = (time.time() - start_llm) * 1000

                print(f"   (🤖 LLM Generated: {llm_latency:.2f}ms)")
                cache.store(prompt=message, response=patient_response)
                base_response = f"{patient_response}\n\n*(🤖 LLM Fallback: {llm_latency:.2f}ms)*"

            except Exception as e:
                print(f"   (❌ LLM Error: {e})")
                base_response = f"... (I'm having trouble thinking right now.) \n\n*(Error: {str(e)})*"
                patient_response = base_response

    # Get Clinical Suggestions
    follow_up_questions, clinical_notes = get_clinical_suggestions(message, patient_response, history)

    # Format analytics display
    analytics_display = format_analytics(analysis)

    # Update history
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": base_response})

    return history, follow_up_questions, clinical_notes, analytics_display

def format_analytics(analysis):
    """Format analytics data for display."""
    score_color = "🟢" if analysis["appropriateness_score"] >= 80 else "🟡" if analysis["appropriateness_score"] >= 60 else "🔴"

    text = f"""### 📊 Your Question Analysis

**Your Question:** "{analysis['current_question']}"

**Clinical Appropriateness:** {score_color} {analysis['appropriateness_score']}/100
*{analysis['feedback']}*

---

### 🎯 Optimal Question for This Phase
**Phase:** {analysis['current_phase']}
**Best Question:** "{analysis['optimal_match']}"
**Match Score:** {analysis['match_score']:.0f}%
**Importance:** {analysis['clinical_importance']}

---

### 👥 What Other Users Asked
**Your question popularity:** {analysis['question_popularity']:.1f}% of users asked this
**Times asked:** {analysis['total_users_asked_this']} times

**Alternative questions others used:**
"""

    for i, alt in enumerate(analysis['popular_alternatives'][:3], 1):
        text += f"{i}. \"{alt['question']}\" - {alt['percentage']:.1f}% of users\n"

    if not analysis['popular_alternatives']:
        text += "*Be the first to explore this question!*\n"

    text += f"\n---\n\n### 💡 Other Optimal Questions for {analysis['current_phase']}\n"
    for i, opt in enumerate(analysis['optimal_questions'][:3], 1):
        text += f"{i}. {opt}\n"

    return text

# --- UI Setup ---
with gr.Blocks(title="Socratic AI: OSCE with Analytics", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🩺 Socratic AI: OSCE Case - Bell's Palsy (with Clinical Analytics)

    **You are the doctor.** Interview the patient and see how your questions compare to optimal clinical practice!

    ### Features:
    - ⚡ **Fast Semantic Cache** - Instant patient responses
    - 💡 **Clickable Suggestions** - One-click follow-up questions
    - 📊 **Clinical Analytics** - See how your questions compare to best practices
    - 👥 **Peer Comparison** - What did other users ask?
    - 🎯 **Optimal Move Analysis** - Like chess engine analysis for medical interviews!
    """)

    suggestions_state = gr.State([])

    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(
                label="Patient Interview",
                height=400,
                show_label=True,
                type="messages"
            )

            # Analytics Display
            gr.Markdown("### 📊 Clinical Analytics")
            analytics_display = gr.Markdown("*Ask a question to see analytics...*")

            # Suggestions area
            gr.Markdown("### 💡 Recommended Follow-up Questions")
            gr.Markdown("*(Click any suggestion below to auto-fill it)*")

            with gr.Row():
                with gr.Column():
                    sug_btn_1 = gr.Button("", visible=False, size="sm")
                    sug_btn_2 = gr.Button("", visible=False, size="sm")
                    sug_btn_3 = gr.Button("", visible=False, size="sm")
                with gr.Column():
                    sug_btn_4 = gr.Button("", visible=False, size="sm")
                    sug_btn_5 = gr.Button("", visible=False, size="sm")
                    sug_btn_6 = gr.Button("", visible=False, size="sm")

            msg = gr.Textbox(
                label="Your Question",
                placeholder="Ask the patient a question or click a suggestion above...",
                show_label=True
            )
            with gr.Row():
                submit = gr.Button("Send", variant="primary")
                clear = gr.Button("Clear Conversation")

        with gr.Column(scale=1):
            gr.Markdown("### 📚 Clinical Pearls")
            clinical_notes_display = gr.Markdown("")

            gr.Markdown("---")
            gr.Markdown("### 📋 Quick Reference")
            gr.Markdown("""
            **Optimal Interview Flow:**
            1. Chief Complaint
            2. Onset/Timing
            3. Progression
            4. Physical Exam
            5. Red Flag Screening
            6. Risk Factors

            **Bell's Palsy Key Points:**
            - Peripheral CN VII palsy
            - Upper + lower face affected
            - Acute onset (<72h)
            - Treat with steroids ± antivirals
            - Eye protection critical
            """)

    # Function to update suggestion buttons
    def update_suggestions(questions):
        updates = []
        for i in range(6):
            if i < len(questions):
                updates.append(gr.update(value=questions[i], visible=True))
            else:
                updates.append(gr.update(value="", visible=False))
        return updates

    def fill_textbox(button_text):
        return button_text

    def respond_and_update(message, history, suggestions_state):
        new_history, follow_ups, notes, analytics_text = respond(message, history, suggestions_state)
        button_updates = update_suggestions(follow_ups)
        return [new_history, analytics_text, notes] + button_updates + [""]

    outputs = [chatbot, analytics_display, clinical_notes_display, sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6, msg]

    msg.submit(respond_and_update, [msg, chatbot, suggestions_state], outputs)
    submit.click(respond_and_update, [msg, chatbot, suggestions_state], outputs)

    sug_btn_1.click(fill_textbox, [sug_btn_1], [msg])
    sug_btn_2.click(fill_textbox, [sug_btn_2], [msg])
    sug_btn_3.click(fill_textbox, [sug_btn_3], [msg])
    sug_btn_4.click(fill_textbox, [sug_btn_4], [msg])
    sug_btn_5.click(fill_textbox, [sug_btn_5], [msg])
    sug_btn_6.click(fill_textbox, [sug_btn_6], [msg])

    clear.click(
        lambda: ([], "*Ask a question to see analytics...*", "", *[gr.update(visible=False) for _ in range(6)]),
        None,
        [chatbot, analytics_display, clinical_notes_display, sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6]
    )

if __name__ == "__main__":
    print("🌟 Launching Analytics Interface...")
    demo.launch(server_name="0.0.0.0", server_port=7863, share=False)
