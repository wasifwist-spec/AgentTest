# OSCE Training System

A comprehensive clinical interview training application with real-time Bayesian differential diagnosis, semantic caching, and lab/imaging ordering functionality.

![OSCE Training System Screenshot](docs/screenshot.png)

## Features

- **Multiple Patient Cases** - Bell's Palsy, Chest Pain (ACS), Appendicitis, Migraine
- **Real-time Differential Diagnosis** - Watch probabilities update as you gather clinical information
- **Lab & Imaging Ordering** - Order tests and see how results affect the differential diagnosis
- **Sensitivity/Specificity Plots** - Visualize diagnostic test characteristics for each diagnosis
- **AI-Powered Responses** - OpenAI GPT integration with Redis semantic caching for fast responses
- **Clinical Suggestions** - Smart question suggestions based on information gain metrics
- **Patient Vitals & Chief Complaint** - See patient demographics, vitals, and presenting complaint

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- OpenAI API key

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Healthcare-AI-Consulting-LLC/WW.git
   cd WW
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**

   Open your browser to: **http://localhost:7890**

### Verify Installation

When the application loads successfully, you should see:
- The OSCE Training System header
- Patient information (demographics, chief complaint, vitals)
- A dropdown to select patient cases
- Suggested questions buttons
- Differential diagnosis panel on the right

## Manual Setup (Without Docker)

### Prerequisites
- Python 3.11+
- Redis Stack (for semantic caching)

### Installation

1. **Install Redis Stack**

   Download and install from: https://redis.io/docs/stack/get-started/install/

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables**
   ```bash
   export OPENAI_API_KEY=your_api_key_here
   export REDIS_URL=redis://localhost:6379
   ```

4. **Run the application**
   ```bash
   python socratic_ai/run_comprehensive.py
   ```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379` |
| `DIFFERENTIAL_CSV` | Path to differential diagnosis database | `data/expanded_symptom_checker.csv` |

## Architecture

```
├── socratic_ai/
│   ├── app_comprehensive.py    # Main application
│   └── run_comprehensive.py    # Entry point
├── cases/                      # Patient case CSV files
├── data/                       # Differential diagnosis database
├── Dockerfile                  # Container definition
├── docker-compose.yml          # Multi-container setup
└── requirements.txt            # Python dependencies
```

## Patient Cases

Each case includes:
- **Patient Demographics** - Age, sex, medical history
- **Chief Complaint** - Presenting symptom
- **Vitals** - BP, HR, RR, Temp, SpO2
- **Initial Differential** - Starting diagnoses with prior probabilities
- **Lab Results** - Case-specific results for all available tests

### Available Cases:
1. **Bell's Palsy** - 48yo male with facial weakness
2. **Chest Pain (ACS)** - 62yo male with HTN/DM presenting with chest pain
3. **Appendicitis** - 25yo male with abdominal pain
4. **Migraine** - 35yo female with headache

## Lab Ordering System

Order from 27+ available labs/imaging studies:
- **Blood Work**: CBC, BMP, CMP, ESR/CRP, Lipase, LFTs, Troponin, BNP, D-Dimer
- **Imaging**: CT Head, MRI Brain, CXR, CT Chest, CT Abdomen, Ultrasound
- **Procedures**: ECG, Lumbar Puncture, Echo

Each lab result updates the differential diagnosis using Bayesian inference based on sensitivity/specificity data.

## Development

### Running Tests
```bash
python -m pytest socratic_ai/tests.py
```

### Adding New Cases
1. Create a CSV file in `cases/` with Q&A pairs
2. Add case definition to `CASES` dict in `app_comprehensive.py`
3. Add case-specific lab results to `LAB_RESULTS`

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or submit a pull request.
