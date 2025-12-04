# Socratic AI: OSCE Case Agent

This folder contains the implementation of an OSCE (Objective Structured Clinical Examination) case agent powered by Semantic Caching.

## Overview

The `osce_agent.ipynb` notebook demonstrates how to:
1.  Load clinical case data (from `../bells_palsy_case.csv`).
2.  Prime a Redis-based Semantic Cache with doctor-patient Q&A pairs.
3.  Simulate a patient encounter where the agent responds instantly to natural language questions.

## How it Works

- **Data Source**: The agent uses the `bells_palsy_case.csv` generated from the `SKILL.md` template.
- **Semantic Cache**: Uses `redisvl` to store vector embeddings of the questions.
- **Fast Retrieval**: When a user asks a question (e.g., "Why are you here?"), the system finds the semantically similar question in the cache (e.g., "What brings you in today?") and returns the pre-defined patient response.

## Prerequisites

- Redis instance running (default: `localhost:6379`)
- Python environment with `redisvl`, `pandas`, `redis` installed.

## Usage

1.  Open `osce_agent.ipynb`.
2.  Run the cells to initialize the cache and load the data.
3.  Use the `ask_patient()` function to interact with the virtual patient.
