# Patient Encounter Simulation

An AI-powered medical interview training system that simulates realistic patient encounters with dynamic Bayesian differential diagnosis updating.

## Features

- **Multiple Patient Cases**: Practice with diverse clinical scenarios including:
  - Bell's Palsy (Neurology)
  - Chest Pain / Acute Coronary Syndrome (Cardiology)
  - Appendicitis (Surgery/GI)
  - Migraine Headache (Neurology)

- **Bayesian Differential Diagnosis**: Watch probabilities update in real-time as you gather clinical information using likelihood ratios (sensitivity/specificity)

- **Semantic Caching**: Redis Stack with vector embeddings for intelligent response caching and similarity matching

- **Information Gain Metrics**: See how much each question reduces diagnostic uncertainty (Shannon entropy)

- **Expert Question Suggestions**: AI-generated example questions to guide your clinical interview

- **4th Grade Patient Responses**: Realistic patient language that avoids medical jargon

## Quick Start with Docker

### Prerequisites
- [Docker](https://www.docker.com/get-started) and Docker Compose installed
- OpenAI API key (for LLM fallback)

### 1. Configure Environment
```bash
cd patient-encounter-simulation

# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_api_key_here
```

### 2. Start the Application
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

### 3. Access the Application
- **Main Application**: http://localhost:7860
- **Redis Insight** (optional): http://localhost:8001

## Manual Installation (Without Docker)

### Prerequisites
- Python 3.11+
- Redis Stack (for semantic caching)

### 1. Install Redis Stack

**Windows:**
```bash
# Download and run Redis Stack
# Or use Docker for Redis only:
docker run -d -p 6379:6379 -p 8001:8001 redis/redis-stack:latest
```

**macOS:**
```bash
brew tap redis-stack/redis-stack
brew install redis-stack
redis-stack-server
```

**Linux:**
```bash
curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list
sudo apt-get update
sudo apt-get install redis-stack-server
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
pip install openai
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 4. Run the Application
```bash
python socratic_ai/run_comprehensive.py
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |
| `OPENAI_API_KEY` | OpenAI API key for LLM fallback | Required |

## Project Structure

```
patient-encounter-simulation/
├── Dockerfile                  # Container definition
├── docker-compose.yml          # Multi-container orchestration
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
├── bells_palsy_case.csv        # Bell's Palsy case data
├── cases/                      # Additional patient cases
│   ├── appendicitis.csv
│   ├── chest_pain_acs.csv
│   └── headache_migraine.csv
└── socratic_ai/
    ├── app_comprehensive.py    # Main application
    └── run_comprehensive.py    # Application launcher
```

## How It Works

### Bayesian Probability Updating

The system uses Bayes' theorem to update differential diagnosis probabilities:

```
Posterior Odds = Prior Odds × Likelihood Ratio

Where:
- Likelihood Ratio (+) = Sensitivity / (1 - Specificity)
- Likelihood Ratio (-) = (1 - Sensitivity) / Specificity
```

Each clinical finding modifies the probability of each diagnosis based on how commonly that finding appears in patients with vs. without each condition.

### Semantic Caching

Patient responses are cached using semantic similarity:
1. User questions are embedded using HuggingFace models
2. Similar questions retrieve cached responses (faster, consistent)
3. Novel questions fall back to OpenAI API
4. Responses are cached for future similar queries

### Information Gain

Questions are ranked by their expected information gain:
- High entropy = More uncertainty about the diagnosis
- Good questions reduce entropy significantly
- The system calculates Shannon entropy before and after each potential finding

## Adding New Cases

1. Create a CSV file in the `cases/` directory with columns:
   - `interaction_type`: Category (Chief_Complaint, HPI_Onset, etc.)
   - `question_variant`: Variant number
   - `doctor_action`: The question asked
   - `patient_response`: How the patient responds
   - `clinical_notes`: Medical interpretation
   - `response_accuracy_level`: Language level

2. Add the case definition to `CASES` in `app_comprehensive.py`

3. Add relevant findings to `CASE_FINDINGS` with sensitivity/specificity values

## Troubleshooting

### Redis Connection Error
```
Cannot connect to Redis. Ensure Docker container is running.
```
**Solution**: Start Redis Stack with `docker-compose up redis` or install locally.

### Port Already in Use
```
Address already in use: 7860
```
**Solution**: Change the port in `docker-compose.yml` or stop conflicting services.

### OpenAI API Errors
Ensure your API key is valid and has available credits. The application will work without it but won't generate LLM fallback responses.

## License

MIT License - See LICENSE file for details.

## Contributing

Contributions welcome! Please submit pull requests for:
- New patient cases
- Additional differential diagnoses
- UI/UX improvements
- Bug fixes

## Credits

Developed by Healthcare AI Consulting LLC
