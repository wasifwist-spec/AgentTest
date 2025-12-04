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
load_dotenv() # Load .env for OPENAI_API_KEY
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CSV_PATH = os.path.join(os.path.dirname(__file__), "../bells_palsy_case.csv")

# --- Initialization ---
print("🚀 Starting Socratic AI OSCE Agent (with LLM Fallback)...")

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
    name="osce-cache",
    vectorizer=vectorizer,
    redis_client=redis_client,
    distance_threshold=0.2
)

# 4. Load Data & Build Context
print(f"📂 Loading case data from {CSV_PATH}...")
patient_context = ""
try:
    df = pd.read_csv(CSV_PATH)
    print(f"   Loaded {len(df)} records.")
    
    # Build a summary context for the LLM
    # We'll aggregate key sections to form the "Persona"
    print("📝 Building Patient Persona...")
    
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

# --- Interaction Logic ---
def respond(message, history):
    """
    Gradio ChatInterface function.
    """
    if not message:
        return ""
        
    print(f"👨‍⚕️ Doctor: {message}")
    
    # 1. Check Cache
    start = time.time()
    results = cache.check(message, num_results=1)
    latency = (time.time() - start) * 1000
    
    if results:
        # Cache HIT
        response = results[0]['response']
        distance = results[0]['vector_distance']
        print(f"   (⚡ Hit: {latency:.2f}ms, Dist: {distance:.4f})")
        return f"{response} \n\n*(⚡ Cache Hit: {latency:.2f}ms)*"
    
    # 2. Cache MISS -> LLM Fallback
    print(f"   (❌ Miss: {latency:.2f}ms) -> Calling LLM...")
    
    if not llm_client:
        return "... (I don't understand, and no AI brain is connected.) \n\n*(❌ Cache Miss & No API Key)*"
        
    try:
        start_llm = time.time()
        completion = llm_client.chat.completions.create(
            model="gpt-4o", # Or gpt-3.5-turbo
            messages=[
                {"role": "system", "content": patient_context},
                {"role": "user", "content": message}
            ],
            temperature=0.7
        )
        llm_response = completion.choices[0].message.content
        llm_latency = (time.time() - start_llm) * 1000
        
        print(f"   (🤖 LLM Generated: {llm_latency:.2f}ms)")
        
        # Store in cache for next time (Learning)
        cache.store(prompt=message, response=llm_response)
        
        return f"{llm_response} \n\n*(🤖 LLM Fallback: {llm_latency:.2f}ms)*"
        
    except Exception as e:
        print(f"   (❌ LLM Error: {e})")
        return f"... (I'm having trouble thinking right now.) \n\n*(Error: {str(e)})*"

# --- UI Setup ---
demo = gr.ChatInterface(
    fn=respond,
    title="Socratic AI: OSCE Case - Bell's Palsy (LLM Enhanced)",
    description="You are the doctor. Interview the patient. \n\n**System**: Semantic Cache (Redis) -> Fallback to GPT-4o (Contextualized with Case Data).",
    examples=[
        "What brings you in today?",
        "When did this start?",
        "Do you have any pain?",
        "Can you smile for me?",
        "Do you have diabetes?",
        "Close your eyes tight."
    ],
    theme=gr.themes.Soft()
)

if __name__ == "__main__":
    print("🌟 Launching Interface...")
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
