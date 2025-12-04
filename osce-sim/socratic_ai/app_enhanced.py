import os
import time
import pandas as pd
import redis
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.utils.vectorize import HFTextVectorizer
from redisvl.extensions.cache.embeddings import EmbeddingsCache

# --- Configuration ---
# Load .env from parent directory (Semantic_Search folder)
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(env_path)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CSV_PATH = os.path.join(os.path.dirname(__file__), "../bells_palsy_case.csv")

# --- Initialization ---
print("🚀 Starting Socratic AI OSCE Agent (Enhanced with Clinical Suggestions)...")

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
    name="osce-cache-enhanced",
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

# --- Clinical Suggestions Database ---
CLINICAL_SUGGESTIONS = {
    # Chief Complaint / Opening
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

    # Timing / Onset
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

    # Symptoms / Presentation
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
    },

    # Pain
    "pain": {
        "keywords": ["pain", "hurt", "ache", "sore", "uncomfortable"],
        "follow_up": [
            "Where exactly is the pain?",
            "How severe is it on a scale of 1-10?",
            "Does anything make it better or worse?",
            "Do you have any headache?"
        ],
        "clinical_notes": [
            "Ear pain common in Bell's Palsy (geniculate ganglion)",
            "Severe headache = consider stroke",
            "Pain timing relative to weakness onset"
        ]
    },

    # Physical Exam
    "physical_exam": {
        "keywords": ["examine", "check", "look at", "show me", "can you"],
        "follow_up": [
            "Can you wrinkle your forehead?",
            "Puff out your cheeks",
            "Stick out your tongue",
            "Follow my finger with your eyes"
        ],
        "clinical_notes": [
            "Forehead sparing = central lesion (stroke)",
            "Complete facial paralysis = peripheral",
            "Check for Bell's phenomenon",
            "Assess for other cranial nerve deficits"
        ]
    },

    # Past Medical History
    "pmh": {
        "keywords": ["medical history", "diabetes", "high blood pressure", "conditions", "health problems"],
        "follow_up": [
            "Do you have diabetes?",
            "Any history of stroke or TIA?",
            "Have you ever had shingles or cold sores?",
            "Are you immunocompromised?"
        ],
        "clinical_notes": [
            "Diabetes increases Bell's Palsy risk",
            "Ramsay Hunt syndrome (herpes zoster)",
            "HIV/Lyme disease in differential",
            "Hypertension = stroke risk"
        ]
    },

    # Medications
    "medications": {
        "keywords": ["medication", "medicine", "pills", "taking", "drugs"],
        "follow_up": [
            "Are you allergic to any medications?",
            "Do you take any blood thinners?",
            "Any recent changes to your medications?"
        ],
        "clinical_notes": [
            "Steroids are first-line for Bell's Palsy",
            "Antivirals may be added (controversial)",
            "Eye protection critical if can't close eye"
        ]
    },

    # Red Flags / Differential
    "red_flags": {
        "keywords": ["weakness", "numbness", "speech", "vision", "dizzy", "balance"],
        "follow_up": [
            "Do you have any weakness in your arms or legs?",
            "Any trouble with speech or swallowing?",
            "Any vision changes or double vision?",
            "Have you had any confusion or memory problems?"
        ],
        "clinical_notes": [
            "🚨 Other neurological deficits = STROKE UNTIL PROVEN OTHERWISE",
            "Facial weakness + limb weakness = central lesion",
            "Isolated facial palsy = likely peripheral",
            "Consider MRI if atypical features"
        ]
    }
}

def get_clinical_suggestions(doctor_question, patient_response, conversation_history):
    """
    Generate clinically relevant follow-up questions and educational notes
    based on the doctor's question and patient's response.
    Returns: (follow_up_questions_list, clinical_notes_text)
    """
    question_lower = doctor_question.lower()

    # Find matching suggestion category
    matched_suggestions = []
    for category, data in CLINICAL_SUGGESTIONS.items():
        if any(keyword in question_lower for keyword in data["keywords"]):
            matched_suggestions.append(data)

    # Default suggestions if no match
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

    # Collect follow-up questions (limit to top 6)
    follow_up_questions = []
    for suggestion in matched_suggestions[:2]:
        for q in suggestion["follow_up"][:3]:
            if q not in follow_up_questions:
                follow_up_questions.append(q)

    # Compile clinical notes
    notes_text = "**Clinical Pearls & Considerations:**\n"
    for suggestion in matched_suggestions[:2]:
        for note in suggestion["clinical_notes"][:3]:
            notes_text += f"- {note}\n"

    return follow_up_questions, notes_text

# --- Interaction Logic ---
def respond(message, history, suggestions_state):
    """
    Enhanced Gradio ChatInterface function with clinical suggestions.
    Returns: (updated_history, follow_up_questions, clinical_notes)
    """
    if not message:
        return history, [], ""

    print(f"👨‍⚕️ Doctor: {message}")

    # 1. Check Cache
    start = time.time()
    results = cache.check(message, num_results=1)
    latency = (time.time() - start) * 1000

    patient_response = ""

    if results:
        # Cache HIT
        patient_response = results[0]['response']
        distance = results[0]['vector_distance']
        print(f"   (⚡ Hit: {latency:.2f}ms, Dist: {distance:.4f})")
        base_response = f"{patient_response}\n\n*(⚡ Cache Hit: {latency:.2f}ms)*"
    else:
        # 2. Cache MISS -> LLM Fallback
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

                # Store in cache for next time
                cache.store(prompt=message, response=patient_response)

                base_response = f"{patient_response}\n\n*(🤖 LLM Fallback: {llm_latency:.2f}ms)*"

            except Exception as e:
                print(f"   (❌ LLM Error: {e})")
                base_response = f"... (I'm having trouble thinking right now.) \n\n*(Error: {str(e)})*"
                patient_response = base_response

    # 3. Get Clinical Suggestions
    follow_up_questions, clinical_notes = get_clinical_suggestions(message, patient_response, history)

    # 4. Update history with user message and assistant response
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": base_response})

    return history, follow_up_questions, clinical_notes

# --- UI Setup ---
with gr.Blocks(title="Socratic AI: OSCE Enhanced", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🩺 Socratic AI: OSCE Case - Bell's Palsy (Enhanced)

    **You are the doctor.** Interview the patient with real-time clinical guidance.

    ### Features:
    - ⚡ **Fast Semantic Cache** - Instant patient responses
    - 💡 **Clickable Suggestions** - One-click follow-up questions
    - 📚 **Educational Notes** - Clinical pearls and diagnostic considerations
    - 🤖 **AI Fallback** - Handles unexpected questions (requires OpenAI API key)
    """)

    # State to store suggestions
    suggestions_state = gr.State([])

    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(
                label="Patient Interview",
                height=500,
                show_label=True,
                type="messages"
            )

            # Suggestions area with clickable buttons
            gr.Markdown("### 💡 Recommended Follow-up Questions")
            gr.Markdown("*(Click any suggestion below to auto-fill it)*")

            # Create a column for suggestion buttons (we'll create 6 button slots)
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
            **Example Starting Questions:**
            - What brings you in today?
            - When did this start?
            - Can you smile for me?

            **Bell's Palsy Key Points:**
            - Peripheral CN VII palsy
            - Upper + lower face affected
            - Acute onset (<72h)
            - Treat with steroids ± antivirals
            - Eye protection critical
            """)

    # Function to update suggestion buttons
    def update_suggestions(questions):
        """Update the visibility and text of suggestion buttons."""
        updates = []
        for i in range(6):
            if i < len(questions):
                updates.append(gr.update(value=questions[i], visible=True))
            else:
                updates.append(gr.update(value="", visible=False))
        return updates

    # Function to handle button clicks and populate the textbox
    def fill_textbox(button_text):
        return button_text

    # Main respond wrapper
    def respond_and_update(message, history, suggestions_state):
        """Main function that handles response and updates UI."""
        new_history, follow_ups, notes = respond(message, history, suggestions_state)

        # Update suggestion buttons
        button_updates = update_suggestions(follow_ups)

        return [new_history, notes] + button_updates + [""]  # Clear textbox at end

    # Event handlers - Submit message
    outputs = [chatbot, clinical_notes_display, sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6, msg]

    msg.submit(
        respond_and_update,
        [msg, chatbot, suggestions_state],
        outputs
    )

    submit.click(
        respond_and_update,
        [msg, chatbot, suggestions_state],
        outputs
    )

    # Event handlers - Suggestion buttons fill textbox
    sug_btn_1.click(fill_textbox, [sug_btn_1], [msg])
    sug_btn_2.click(fill_textbox, [sug_btn_2], [msg])
    sug_btn_3.click(fill_textbox, [sug_btn_3], [msg])
    sug_btn_4.click(fill_textbox, [sug_btn_4], [msg])
    sug_btn_5.click(fill_textbox, [sug_btn_5], [msg])
    sug_btn_6.click(fill_textbox, [sug_btn_6], [msg])

    # Clear conversation
    clear.click(lambda: ([], "", *[gr.update(visible=False) for _ in range(6)]), None, [chatbot, clinical_notes_display, sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6])

if __name__ == "__main__":
    print("🌟 Launching Enhanced Interface...")
    demo.launch(server_name="0.0.0.0", server_port=7861, share=False)
