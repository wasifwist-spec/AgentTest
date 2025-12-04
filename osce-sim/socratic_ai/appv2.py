import os
import time
import json
import asyncio
import pandas as pd
import redis
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.utils.vectorize import HFTextVectorizer
from redisvl.extensions.cache.embeddings import EmbeddingsCache
from google.cloud import texttospeech
import edge_tts

# --- Configuration ---
load_dotenv()
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CSV_PATH = os.path.join(os.path.dirname(__file__), "../bells_palsy_case.csv")

# --- Initialization ---
print("🚀 Starting Socratic AI OSCE Agent v2 (with Fast Audio)...")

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

# 3. Initialize Google TTS Client
try:
    tts_client = texttospeech.TextToSpeechClient()
    print("✅ Google Cloud TTS Client initialized")
except Exception as e:
    tts_client = None
    print(f"⚠️ Google Cloud TTS Client failed to initialize: {e}. Falling back to Edge TTS.")

# 4. Initialize Cache
print("⚙️ Initializing Semantic Cache...")
vectorizer = HFTextVectorizer(
    model="redis/langcache-embed-v1",
    cache=EmbeddingsCache(redis_client=redis_client, ttl=3600)
)

cache = SemanticCache(
    name="osce-cache-v2",
    vectorizer=vectorizer,
    redis_client=redis_client,
    distance_threshold=0.2
)

# 5. Load Data & Build Context
print(f"📂 Loading case data from {CSV_PATH}...")
patient_context = ""
try:
    df = pd.read_csv(CSV_PATH)
    print(f"   Loaded {len(df)} records.")
    
    # Build a summary context for the LLM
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
    
    print("🧠 Priming cache with metadata...")
    start_time = time.time()
    for _, row in df.iterrows():
        # Store metadata for SOAP note population
        meta = {
            "interaction_type": str(row['interaction_type']),
            "clinical_notes": str(row['clinical_notes'])
        }
        cache.store(
            prompt=row['doctor_action'],
            response=row['patient_response'],
            metadata=meta
        )
    duration = time.time() - start_time
    print(f"✅ Cache primed in {duration:.2f} seconds.")
    
except Exception as e:
    print(f"❌ Error loading data: {e}")
    raise

# --- Helper Functions ---

async def _gen_edge_tts(text, filename):
    """Async helper to generate speech using Edge TTS."""
    # en-US-ChristopherNeural is a good male voice
    communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural", rate="+50%")
    await communicate.save(filename)

def synthesize_speech(text):
    """Synthesizes speech using Google Cloud TTS or Edge TTS fallback."""
    output_file = f"/tmp/patient_voice_{int(time.time())}.mp3"
    
    # Try Google Cloud TTS first
    if tts_client:
        try:
            synthesis_input = texttospeech.SynthesisInput(text=text)
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                name="en-US-Chirp3-HD-Zubenelgenubi"
            )
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.3
            )
            response = tts_client.synthesize_speech(
                input=synthesis_input, voice=voice, audio_config=audio_config
            )
            with open(output_file, "wb") as out:
                out.write(response.audio_content)
            return output_file
        except Exception as e:
            print(f"⚠️ Google Cloud TTS Error: {e}. Switching to Edge TTS.")
    
    # Fallback to Edge TTS
    try:
        asyncio.run(_gen_edge_tts(text, output_file))
        return output_file
    except Exception as e:
        print(f"❌ Edge TTS Error: {e}")
        return None

def update_soap_state(current_soap, interaction_type, note):
    """Updates the SOAP dictionary based on interaction type."""
    if not note or note == "nan":
        return current_soap
        
    # Mapping
    section = "Subjective" # Default
    if interaction_type.startswith("PE_") or interaction_type.startswith("Labs") or interaction_type.startswith("Imaging"):
        section = "Objective"
    elif interaction_type.startswith("Diagnostic_Plan"):
        section = "Assessment/Plan"
    
    # Append if unique
    if note not in current_soap[section]:
        current_soap[section].append(note)
        
    return current_soap

def format_soap_display(soap_state):
    """Formats the SOAP dictionary into a readable string."""
    text = "## SOAP Note\n\n"
    
    text += "### Subjective\n"
    for item in soap_state["Subjective"]:
        text += f"- {item}\n"
    
    text += "\n### Objective\n"
    for item in soap_state["Objective"]:
        text += f"- {item}\n"
        
    text += "\n### Assessment/Plan\n"
    for item in soap_state["Assessment/Plan"]:
        text += f"- {item}\n"
        
    return text

# --- Interaction Logic ---

def respond(message, chat_history, soap_state, ddx_text):
    """
    Main interaction handler.
    """
    if not message:
        return chat_history, soap_state, format_soap_display(soap_state), None
        
    print(f"👨‍⚕️ Doctor: {message}")
    
    # 1. Check Cache
    start = time.time()
    results = cache.check(message, num_results=1)
    latency = (time.time() - start) * 1000
    
    response_text = ""
    audio_path = None
    
    if results:
        # Cache HIT
        response_text = results[0]['response']
        distance = results[0]['vector_distance']
        metadata = results[0]['metadata']
        
        print(f"   (⚡ Hit: {latency:.2f}ms, Dist: {distance:.4f})")
        
        # Update SOAP
        if metadata:
            soap_state = update_soap_state(soap_state, metadata.get('interaction_type', ''), metadata.get('clinical_notes', ''))
            
        chat_history.append({"role": "user", "content": message})
        chat_history.append({"role": "assistant", "content": f"{response_text} ⚡"})
        
    else:
        # Cache MISS -> LLM Fallback
        print(f"   (❌ Miss: {latency:.2f}ms) -> Calling LLM...")
        
        if not llm_client:
             response_text = "... (I don't understand, and no AI brain is connected.)"
             chat_history.append({"role": "user", "content": message})
             chat_history.append({"role": "assistant", "content": f"{response_text} ❌"})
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
                llm_response = completion.choices[0].message.content
                llm_latency = (time.time() - start_llm) * 1000
                
                response_text = llm_response
                print(f"   (🤖 LLM Generated: {llm_latency:.2f}ms)")
                
                # Store in cache (Learning)
                cache.store(prompt=message, response=llm_response)
                
                chat_history.append({"role": "user", "content": message})
                chat_history.append({"role": "assistant", "content": f"{response_text} 🤖"})
                
            except Exception as e:
                print(f"   (❌ LLM Error: {e})")
                response_text = "... (I'm having trouble thinking right now.)"
                chat_history.append({"role": "user", "content": message})
                chat_history.append({"role": "assistant", "content": f"{response_text} ⚠️"})

    # Generate Voice
    audio_path = synthesize_speech(response_text)
    
    return chat_history, soap_state, format_soap_display(soap_state), audio_path

# --- UI Setup ---
with gr.Blocks(title="Socratic AI: OSCE Case v2", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Socratic AI: OSCE Case - Bell's Palsy (v2)")
    
    # State for SOAP Note
    soap_state = gr.State({"Subjective": [], "Objective": [], "Assessment/Plan": []})
    
    with gr.Row():
        # Left Column: DDx Whiteboard
        with gr.Column(scale=1):
            gr.Markdown("### 📝 Differential Diagnosis")
            ddx_input = gr.TextArea(
                label="Whiteboard", 
                placeholder="Type your differential diagnoses here...",
                lines=20
            )
            
        # Middle Column: Patient Interaction
        with gr.Column(scale=2):
            gr.Markdown("### 👨‍⚕️ Patient Interview")
            chatbot = gr.Chatbot(label="Conversation", height=500, type="messages")
            msg = gr.Textbox(label="Your Question", placeholder="Ask the patient something...")
            audio_output = gr.Audio(label="Patient Voice", autoplay=True, type="filepath")
            clear = gr.Button("Clear Conversation")
            
        # Right Column: SOAP Note
        with gr.Column(scale=1):
            gr.Markdown("### 📋 Automated SOAP Note")
            soap_display = gr.Markdown("## SOAP Note\n\nWaiting for critical information...")
            
    # Event Handling
    msg.submit(
        respond, 
        [msg, chatbot, soap_state, ddx_input], 
        [chatbot, soap_state, soap_display, audio_output]
    )
    msg.submit(lambda: "", None, msg) # Clear input box
    
    clear.click(lambda: [], None, chatbot, queue=False)

if __name__ == "__main__":
    print("🌟 Launching Interface v2...")
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False, allowed_paths=["/tmp"])
