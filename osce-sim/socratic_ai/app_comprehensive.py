"""
Comprehensive OSCE Training Application
Features:
1. Multiple patient cases (Bell's Palsy, Chest Pain, Appendicitis, Migraine)
2. Differential diagnosis engine with Bayesian updating
3. Clinical relevancy ranking with information gain metrics
4. Real-time differential probability display
5. Example expert comparison (LLM-generated, not real expert data)
"""

import os
import time
import json
import re
import math
import io
import base64
import pandas as pd
import redis
import gradio as gr
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from dotenv import load_dotenv
from openai import OpenAI
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.utils.vectorize import HFTextVectorizer
from redisvl.extensions.cache.embeddings import EmbeddingsCache
from collections import defaultdict
from datetime import datetime

# --- Configuration ---
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(env_path)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DIFFERENTIAL_CSV = os.getenv("DIFFERENTIAL_CSV", os.path.join(os.path.dirname(__file__), "..", "data", "expanded_symptom_checker.csv"))

# --- Case Definitions ---
CASES = {
    "bells_palsy": {
        "name": "Bell's Palsy",
        "csv_path": os.path.join(os.path.dirname(__file__), "../bells_palsy_case.csv"),
        "true_diagnosis": "Bell's Palsy",
        "chief_complaint": "Facial weakness",
        "patient_demographics": "48-year-old male",
        "vitals": {"BP": "128/82", "HR": "76", "RR": "16", "Temp": "98.6°F", "SpO2": "99%"},
        "initial_differentials": ["Bell's Palsy", "Stroke", "Brain Tumor", "Lyme Disease", "Ramsay Hunt Syndrome"],
        "category": "Neurology"
    },
    "chest_pain": {
        "name": "Chest Pain - ACS",
        "csv_path": os.path.join(os.path.dirname(__file__), "../cases/chest_pain_acs.csv"),
        "true_diagnosis": "Acute Coronary Syndrome",
        "chief_complaint": "Chest pain",
        "patient_demographics": "62-year-old male with HTN, DM, CAD",
        "vitals": {"BP": "158/95", "HR": "92", "RR": "20", "Temp": "98.4°F", "SpO2": "96%"},
        "initial_differentials": ["Acute Coronary Syndrome", "Pulmonary Embolism", "Aortic Dissection", "GERD", "Musculoskeletal Pain", "Pericarditis"],
        "category": "Cardiology"
    },
    "appendicitis": {
        "name": "Appendicitis",
        "csv_path": os.path.join(os.path.dirname(__file__), "../cases/appendicitis.csv"),
        "true_diagnosis": "Appendicitis",
        "chief_complaint": "Abdominal pain",
        "patient_demographics": "25-year-old male",
        "vitals": {"BP": "118/72", "HR": "98", "RR": "18", "Temp": "100.8°F", "SpO2": "99%"},
        "initial_differentials": ["Appendicitis", "Gastroenteritis", "Mesenteric Adenitis", "Kidney Stone", "Ovarian Torsion", "Ectopic Pregnancy"],
        "category": "Surgery/GI"
    },
    "migraine": {
        "name": "Migraine Headache",
        "csv_path": os.path.join(os.path.dirname(__file__), "../cases/headache_migraine.csv"),
        "true_diagnosis": "Migraine",
        "chief_complaint": "Headache",
        "patient_demographics": "35-year-old female with headache history",
        "vitals": {"BP": "122/78", "HR": "72", "RR": "14", "Temp": "98.2°F", "SpO2": "100%"},
        "initial_differentials": ["Migraine", "Tension Headache", "Cluster Headache", "Subarachnoid Hemorrhage", "Meningitis", "Brain Tumor"],
        "category": "Neurology"
    }
}

# --- Lab Work System ---
# Universal lab catalog - all labs available for all cases
# Results are case-specific but all labs can be ordered
UNIVERSAL_LABS = {
    # Basic Blood Work
    "CBC": {
        "name": "Complete Blood Count",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },
    "BMP": {
        "name": "Basic Metabolic Panel",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },
    "CMP": {
        "name": "Comprehensive Metabolic Panel",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },
    "ESR_CRP": {
        "name": "ESR and CRP (Inflammatory Markers)",
        "category": "Blood Work",
        "turnaround": "2 hours",
    },
    "Lipase": {
        "name": "Serum Lipase",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },
    "LFTs": {
        "name": "Liver Function Tests",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },
    "Lipid_Panel": {
        "name": "Lipid Panel",
        "category": "Blood Work",
        "turnaround": "2 hours",
    },
    "PT_INR": {
        "name": "PT/INR Coagulation",
        "category": "Blood Work",
        "turnaround": "1 hour",
    },

    # Cardiac Markers
    "Troponin": {
        "name": "High-Sensitivity Troponin I (serial)",
        "category": "Cardiac",
        "turnaround": "1 hour",
    },
    "BNP": {
        "name": "B-type Natriuretic Peptide",
        "category": "Cardiac",
        "turnaround": "1 hour",
    },
    "D_Dimer": {
        "name": "D-Dimer",
        "category": "Cardiac/Hematology",
        "turnaround": "1 hour",
    },

    # Infectious Disease
    "Lyme_Serology": {
        "name": "Lyme Disease Serology (ELISA + Western Blot)",
        "category": "Infectious Disease",
        "turnaround": "2-3 days",
    },
    "Blood_Culture": {
        "name": "Blood Cultures x2",
        "category": "Infectious Disease",
        "turnaround": "24-48 hours",
    },
    "Procalcitonin": {
        "name": "Procalcitonin",
        "category": "Infectious Disease",
        "turnaround": "2 hours",
    },

    # Urine Tests
    "Urinalysis": {
        "name": "Urinalysis with Microscopy",
        "category": "Urine",
        "turnaround": "30 minutes",
    },
    "Urine_hCG": {
        "name": "Urine Pregnancy Test",
        "category": "Urine",
        "turnaround": "15 minutes",
    },
    "Urine_Culture": {
        "name": "Urine Culture",
        "category": "Urine",
        "turnaround": "24-48 hours",
    },

    # Imaging - Head/Neuro
    "CT_Head": {
        "name": "CT Head without Contrast",
        "category": "Imaging - Neuro",
        "turnaround": "30 minutes",
    },
    "CT_Head_Contrast": {
        "name": "CT Head with Contrast",
        "category": "Imaging - Neuro",
        "turnaround": "45 minutes",
    },
    "MRI_Brain": {
        "name": "MRI Brain with and without Contrast",
        "category": "Imaging - Neuro",
        "turnaround": "2-4 hours",
    },
    "CTA_Head": {
        "name": "CT Angiography Head/Neck",
        "category": "Imaging - Neuro",
        "turnaround": "1 hour",
    },

    # Imaging - Chest
    "CXR": {
        "name": "Chest X-Ray (PA and Lateral)",
        "category": "Imaging - Chest",
        "turnaround": "30 minutes",
    },
    "CT_Chest": {
        "name": "CT Chest with Contrast (PE Protocol)",
        "category": "Imaging - Chest",
        "turnaround": "1 hour",
    },

    # Imaging - Abdomen
    "CT_Abdomen": {
        "name": "CT Abdomen/Pelvis with Contrast",
        "category": "Imaging - Abdomen",
        "turnaround": "1 hour",
    },
    "Ultrasound_RUQ": {
        "name": "RUQ Ultrasound (Gallbladder)",
        "category": "Imaging - Abdomen",
        "turnaround": "1 hour",
    },
    "Ultrasound_Pelvis": {
        "name": "Pelvic Ultrasound",
        "category": "Imaging - Abdomen",
        "turnaround": "1 hour",
    },

    # Procedures
    "ECG": {
        "name": "12-Lead Electrocardiogram",
        "category": "Procedures",
        "turnaround": "10 minutes",
    },
    "Lumbar_Puncture": {
        "name": "Lumbar Puncture with CSF Analysis",
        "category": "Procedures",
        "turnaround": "2 hours",
    },
    "Echo": {
        "name": "Echocardiogram (TTE)",
        "category": "Procedures",
        "turnaround": "1-2 hours",
    },
}

# Case-specific lab results - what the patient's results actually show
LAB_RESULTS = {
    "bells_palsy": {
        "CBC": {"result": "WBC 7.2, Hgb 14.1, Plt 245 - All within normal limits", "interpretation": "Normal CBC", "finding": "normal CBC"},
        "BMP": {"result": "Na 140, K 4.1, Cl 102, CO2 24, BUN 15, Cr 1.0, Glucose 95", "interpretation": "Normal electrolytes and kidney function", "finding": "normal BMP"},
        "CMP": {"result": "All values within normal limits including LFTs", "interpretation": "Normal comprehensive panel", "finding": "normal CMP"},
        "ESR_CRP": {"result": "ESR 12 mm/hr, CRP 0.4 mg/dL", "interpretation": "No significant inflammation", "finding": "normal inflammatory markers"},
        "Lipase": {"result": "45 U/L (normal)", "interpretation": "Normal lipase", "finding": "normal lipase"},
        "LFTs": {"result": "AST 25, ALT 22, Alk Phos 65, T.Bili 0.8", "interpretation": "Normal liver function", "finding": "normal LFTs"},
        "Lipid_Panel": {"result": "Total Chol 195, LDL 110, HDL 55, Trig 120", "interpretation": "Normal lipid panel", "finding": "normal lipids"},
        "PT_INR": {"result": "PT 12.5s, INR 1.0", "interpretation": "Normal coagulation", "finding": "normal coagulation"},
        "Troponin": {"result": "< 0.01 ng/mL (normal)", "interpretation": "No myocardial injury", "finding": "normal troponin"},
        "BNP": {"result": "45 pg/mL (normal)", "interpretation": "No cardiac strain", "finding": "normal BNP"},
        "D_Dimer": {"result": "0.3 mcg/mL (normal)", "interpretation": "Low probability of thrombosis", "finding": "normal D-dimer"},
        "Lyme_Serology": {"result": "ELISA: Negative, Western Blot: Not performed", "interpretation": "No evidence of Lyme disease", "finding": "negative Lyme serology"},
        "Blood_Culture": {"result": "No growth at 48 hours", "interpretation": "No bacteremia", "finding": "negative blood cultures"},
        "Procalcitonin": {"result": "0.08 ng/mL (normal)", "interpretation": "Bacterial infection unlikely", "finding": "normal procalcitonin"},
        "Urinalysis": {"result": "Clear, Sp Gr 1.015, pH 6.0, no blood/WBC/bacteria", "interpretation": "Normal urinalysis", "finding": "normal urinalysis"},
        "Urine_hCG": {"result": "Negative", "interpretation": "Not pregnant", "finding": "negative pregnancy test"},
        "Urine_Culture": {"result": "No growth", "interpretation": "No UTI", "finding": "negative urine culture"},
        "CT_Head": {"result": "No acute intracranial hemorrhage. No mass effect. No midline shift.", "interpretation": "Normal CT head", "finding": "normal CT head"},
        "CT_Head_Contrast": {"result": "No enhancing lesions. No acute abnormality.", "interpretation": "Normal CT with contrast", "finding": "normal CT head with contrast"},
        "MRI_Brain": {"result": "No acute infarct. No mass lesion. No enhancement of facial nerve.", "interpretation": "Normal MRI, no stroke or tumor", "finding": "normal brain MRI"},
        "CTA_Head": {"result": "No aneurysm. No vascular occlusion. Normal cerebral vasculature.", "interpretation": "Normal CTA", "finding": "normal CTA head"},
        "CXR": {"result": "Heart size normal. Lungs clear. No infiltrates.", "interpretation": "Normal chest x-ray", "finding": "normal CXR"},
        "CT_Chest": {"result": "No pulmonary embolism. Lungs clear.", "interpretation": "No PE", "finding": "normal CT chest"},
        "CT_Abdomen": {"result": "Normal appendix. No acute abdominal pathology.", "interpretation": "Normal CT abdomen", "finding": "normal CT abdomen"},
        "Ultrasound_RUQ": {"result": "Gallbladder normal. No stones. No wall thickening.", "interpretation": "Normal RUQ ultrasound", "finding": "normal RUQ US"},
        "Ultrasound_Pelvis": {"result": "Normal uterus and ovaries.", "interpretation": "Normal pelvic ultrasound", "finding": "normal pelvic US"},
        "ECG": {"result": "Normal sinus rhythm. No ST changes. No arrhythmia.", "interpretation": "Normal ECG", "finding": "normal ECG"},
        "Lumbar_Puncture": {"result": "Opening pressure 14, WBC 2, RBC 0, Protein 35, Glucose 65. Clear.", "interpretation": "Normal CSF", "finding": "normal CSF"},
        "Echo": {"result": "EF 60%. No wall motion abnormalities. Normal valves.", "interpretation": "Normal echocardiogram", "finding": "normal echo"},
    },
    "chest_pain": {
        "CBC": {"result": "WBC 9.5, Hgb 13.8, Plt 265", "interpretation": "Normal CBC", "finding": "normal CBC"},
        "BMP": {"result": "Na 138, K 4.5, Cl 101, CO2 22, BUN 18, Cr 1.1, Glucose 165", "interpretation": "Stress hyperglycemia, otherwise normal", "finding": "stress hyperglycemia"},
        "CMP": {"result": "Glucose 165 (elevated), otherwise normal", "interpretation": "Stress response", "finding": "stress hyperglycemia"},
        "ESR_CRP": {"result": "ESR 18 mm/hr, CRP 1.2 mg/dL (mildly elevated)", "interpretation": "Mild inflammation consistent with ACS", "finding": "mildly elevated inflammatory markers"},
        "Lipase": {"result": "52 U/L (normal)", "interpretation": "Normal lipase", "finding": "normal lipase"},
        "LFTs": {"result": "AST 45, ALT 38, Alk Phos 70, T.Bili 0.9", "interpretation": "Mildly elevated transaminases (can be seen in ACS)", "finding": "mildly elevated LFTs"},
        "Lipid_Panel": {"result": "Total Chol 245, LDL 165, HDL 35, Trig 220", "interpretation": "Dyslipidemia - significant CAD risk factor", "finding": "dyslipidemia"},
        "PT_INR": {"result": "PT 12.8s, INR 1.0", "interpretation": "Normal coagulation", "finding": "normal coagulation"},
        "Troponin": {"result": "Initial: 0.08 ng/mL (elevated), 3-hour: 0.24 ng/mL (rising)", "interpretation": "Elevated and rising - myocardial injury", "finding": "elevated troponin"},
        "BNP": {"result": "450 pg/mL (elevated)", "interpretation": "Cardiac strain present", "finding": "elevated BNP"},
        "D_Dimer": {"result": "0.8 mcg/mL (mildly elevated)", "interpretation": "Mildly elevated, non-specific", "finding": "elevated D-dimer"},
        "Lyme_Serology": {"result": "Negative", "interpretation": "No Lyme disease", "finding": "negative Lyme serology"},
        "Blood_Culture": {"result": "Pending", "interpretation": "Results in 24-48 hours", "finding": "blood cultures pending"},
        "Procalcitonin": {"result": "0.12 ng/mL (normal)", "interpretation": "Bacterial infection unlikely", "finding": "normal procalcitonin"},
        "Urinalysis": {"result": "Sp Gr 1.020, trace protein", "interpretation": "Mildly concentrated, otherwise normal", "finding": "normal urinalysis"},
        "Urine_hCG": {"result": "N/A (male patient)", "interpretation": "Not applicable", "finding": "not applicable"},
        "Urine_Culture": {"result": "No growth", "interpretation": "No UTI", "finding": "negative urine culture"},
        "CT_Head": {"result": "No acute intracranial abnormality.", "interpretation": "Normal CT head", "finding": "normal CT head"},
        "CT_Head_Contrast": {"result": "No enhancing lesions.", "interpretation": "Normal", "finding": "normal CT head with contrast"},
        "MRI_Brain": {"result": "No acute findings.", "interpretation": "Normal MRI brain", "finding": "normal brain MRI"},
        "CTA_Head": {"result": "Normal cerebral vasculature.", "interpretation": "Normal CTA", "finding": "normal CTA head"},
        "CXR": {"result": "Heart size normal. Lungs clear. No widened mediastinum.", "interpretation": "No aortic dissection signs on CXR", "finding": "normal CXR"},
        "CT_Chest": {"result": "No pulmonary embolism. No aortic dissection.", "interpretation": "PE and dissection ruled out", "finding": "no PE on CT"},
        "CT_Abdomen": {"result": "Normal abdominal structures.", "interpretation": "Normal CT abdomen", "finding": "normal CT abdomen"},
        "Ultrasound_RUQ": {"result": "Normal gallbladder.", "interpretation": "Normal", "finding": "normal RUQ US"},
        "Ultrasound_Pelvis": {"result": "N/A (male patient)", "interpretation": "Not indicated", "finding": "not applicable"},
        "ECG": {"result": "ST elevations V2-V5, reciprocal depressions II, III, aVF", "interpretation": "STEMI - Anterior wall MI", "finding": "ST elevation on ECG"},
        "Lumbar_Puncture": {"result": "Not indicated for chest pain", "interpretation": "Not performed", "finding": "not indicated"},
        "Echo": {"result": "EF 40%. Anterior wall hypokinesis. Mild MR.", "interpretation": "Reduced EF with wall motion abnormality consistent with MI", "finding": "reduced EF on echo"},
    },
    "appendicitis": {
        "CBC": {"result": "WBC 14.5 with 85% neutrophils (left shift), Hgb 14.0, Plt 280", "interpretation": "Leukocytosis with left shift - infection likely", "finding": "leukocytosis"},
        "BMP": {"result": "Na 139, K 3.8, Cl 103, CO2 23, BUN 12, Cr 0.9, Glucose 102", "interpretation": "Normal electrolytes", "finding": "normal BMP"},
        "CMP": {"result": "Mild transaminase elevation, otherwise normal", "interpretation": "Mild stress response", "finding": "normal CMP"},
        "ESR_CRP": {"result": "ESR 35 mm/hr, CRP 8.5 mg/dL (elevated)", "interpretation": "Significant inflammation", "finding": "elevated inflammatory markers"},
        "Lipase": {"result": "45 U/L (normal)", "interpretation": "Pancreatitis unlikely", "finding": "normal lipase"},
        "LFTs": {"result": "AST 32, ALT 28, Alk Phos 68, T.Bili 0.7", "interpretation": "Normal liver function", "finding": "normal LFTs"},
        "Lipid_Panel": {"result": "Total Chol 180, LDL 100, HDL 50, Trig 110", "interpretation": "Normal lipids", "finding": "normal lipids"},
        "PT_INR": {"result": "PT 12.2s, INR 1.0", "interpretation": "Normal coagulation", "finding": "normal coagulation"},
        "Troponin": {"result": "< 0.01 ng/mL (normal)", "interpretation": "No cardiac involvement", "finding": "normal troponin"},
        "BNP": {"result": "35 pg/mL (normal)", "interpretation": "No cardiac strain", "finding": "normal BNP"},
        "D_Dimer": {"result": "0.4 mcg/mL (normal)", "interpretation": "DVT/PE unlikely", "finding": "normal D-dimer"},
        "Lyme_Serology": {"result": "Negative", "interpretation": "No Lyme disease", "finding": "negative Lyme serology"},
        "Blood_Culture": {"result": "No growth at 24 hours", "interpretation": "No bacteremia so far", "finding": "negative blood cultures"},
        "Procalcitonin": {"result": "0.8 ng/mL (mildly elevated)", "interpretation": "Possible bacterial infection", "finding": "elevated procalcitonin"},
        "Urinalysis": {"result": "Sp Gr 1.025, pH 6.0, no blood, no WBCs, no bacteria", "interpretation": "Normal - kidney stone less likely", "finding": "normal urinalysis"},
        "Urine_hCG": {"result": "Negative", "interpretation": "Not pregnant - ectopic ruled out", "finding": "negative pregnancy test"},
        "Urine_Culture": {"result": "No growth", "interpretation": "No UTI", "finding": "negative urine culture"},
        "CT_Head": {"result": "Normal (not indicated for abdominal pain)", "interpretation": "Normal", "finding": "normal CT head"},
        "CT_Head_Contrast": {"result": "Not indicated", "interpretation": "Not indicated", "finding": "not indicated"},
        "MRI_Brain": {"result": "Not indicated for abdominal pain", "interpretation": "Not indicated", "finding": "not indicated"},
        "CTA_Head": {"result": "Not indicated", "interpretation": "Not indicated", "finding": "not indicated"},
        "CXR": {"result": "Lungs clear. No free air under diaphragm.", "interpretation": "No perforation", "finding": "normal CXR"},
        "CT_Chest": {"result": "Clear lungs, no PE.", "interpretation": "Normal", "finding": "normal CT chest"},
        "CT_Abdomen": {"result": "Dilated appendix (12mm) with periappendiceal fat stranding. No free air. No abscess.", "interpretation": "Acute uncomplicated appendicitis", "finding": "CT appendicitis findings"},
        "Ultrasound_RUQ": {"result": "Normal gallbladder. No cholecystitis.", "interpretation": "Gallbladder not the cause", "finding": "normal RUQ US"},
        "Ultrasound_Pelvis": {"result": "Normal ovaries bilaterally. No free fluid.", "interpretation": "Ovarian pathology ruled out", "finding": "normal pelvic US"},
        "ECG": {"result": "Normal sinus rhythm. No ST changes.", "interpretation": "No cardiac cause", "finding": "normal ECG"},
        "Lumbar_Puncture": {"result": "Not indicated for abdominal pain", "interpretation": "Not indicated", "finding": "not indicated"},
        "Echo": {"result": "Not indicated", "interpretation": "Not indicated", "finding": "not indicated"},
    },
    "migraine": {
        "CBC": {"result": "WBC 6.8, Hgb 13.5, Plt 220", "interpretation": "Normal CBC", "finding": "normal CBC"},
        "BMP": {"result": "Na 141, K 4.0, Cl 102, CO2 25, BUN 14, Cr 0.8, Glucose 90", "interpretation": "Normal electrolytes", "finding": "normal BMP"},
        "CMP": {"result": "All values within normal limits", "interpretation": "Normal comprehensive panel", "finding": "normal CMP"},
        "ESR_CRP": {"result": "ESR 8 mm/hr, CRP 0.2 mg/dL", "interpretation": "No inflammation - meningitis less likely", "finding": "normal inflammatory markers"},
        "Lipase": {"result": "38 U/L (normal)", "interpretation": "Normal lipase", "finding": "normal lipase"},
        "LFTs": {"result": "AST 22, ALT 20, Alk Phos 58, T.Bili 0.6", "interpretation": "Normal liver function", "finding": "normal LFTs"},
        "Lipid_Panel": {"result": "Total Chol 185, LDL 105, HDL 52, Trig 95", "interpretation": "Normal lipids", "finding": "normal lipids"},
        "PT_INR": {"result": "PT 12.0s, INR 1.0", "interpretation": "Normal coagulation", "finding": "normal coagulation"},
        "Troponin": {"result": "< 0.01 ng/mL (normal)", "interpretation": "No cardiac involvement", "finding": "normal troponin"},
        "BNP": {"result": "28 pg/mL (normal)", "interpretation": "No cardiac strain", "finding": "normal BNP"},
        "D_Dimer": {"result": "0.25 mcg/mL (normal)", "interpretation": "Thrombosis unlikely", "finding": "normal D-dimer"},
        "Lyme_Serology": {"result": "Negative", "interpretation": "No Lyme disease", "finding": "negative Lyme serology"},
        "Blood_Culture": {"result": "No growth", "interpretation": "No bacteremia", "finding": "negative blood cultures"},
        "Procalcitonin": {"result": "0.05 ng/mL (normal)", "interpretation": "Bacterial infection very unlikely", "finding": "normal procalcitonin"},
        "Urinalysis": {"result": "Clear, Sp Gr 1.012, pH 6.5, negative for all", "interpretation": "Normal urinalysis", "finding": "normal urinalysis"},
        "Urine_hCG": {"result": "Negative", "interpretation": "Not pregnant", "finding": "negative pregnancy test"},
        "Urine_Culture": {"result": "No growth", "interpretation": "No UTI", "finding": "negative urine culture"},
        "CT_Head": {"result": "No hemorrhage. No mass. No hydrocephalus. Normal gray-white.", "interpretation": "SAH and tumor ruled out", "finding": "normal CT head"},
        "CT_Head_Contrast": {"result": "No enhancing lesions. No abnormality.", "interpretation": "Normal", "finding": "normal CT head with contrast"},
        "MRI_Brain": {"result": "No acute infarct. No mass. No aneurysm on MRA.", "interpretation": "Normal MRI - tumor ruled out", "finding": "normal brain MRI"},
        "CTA_Head": {"result": "No aneurysm. Normal cerebral vasculature.", "interpretation": "No vascular cause for headache", "finding": "normal CTA head"},
        "CXR": {"result": "Heart and lungs normal.", "interpretation": "Normal chest x-ray", "finding": "normal CXR"},
        "CT_Chest": {"result": "No acute findings.", "interpretation": "Normal", "finding": "normal CT chest"},
        "CT_Abdomen": {"result": "Normal abdominal structures.", "interpretation": "Normal (not indicated)", "finding": "normal CT abdomen"},
        "Ultrasound_RUQ": {"result": "Normal gallbladder.", "interpretation": "Normal", "finding": "normal RUQ US"},
        "Ultrasound_Pelvis": {"result": "Normal uterus and ovaries.", "interpretation": "Normal", "finding": "normal pelvic US"},
        "ECG": {"result": "Normal sinus rhythm.", "interpretation": "Normal ECG", "finding": "normal ECG"},
        "Lumbar_Puncture": {"result": "Opening pressure 14, WBC 2, RBC 0, Protein 35, Glucose 65. Crystal clear.", "interpretation": "Normal CSF - meningitis and SAH ruled out", "finding": "normal CSF"},
        "Echo": {"result": "Normal EF and structure.", "interpretation": "Normal echocardiogram", "finding": "normal echo"},
    },
}

# Sensitivity/Specificity for lab findings by diagnosis
# Format: finding_name: {diagnosis: (sensitivity, specificity)}
LAB_FINDINGS_SENS_SPEC = {
    # Normal findings (generally non-discriminatory)
    "normal CBC": {"Bell's Palsy": (0.85, 0.30), "Stroke": (0.70, 0.35), "Brain Tumor": (0.60, 0.40), "Lyme Disease": (0.50, 0.50), "Ramsay Hunt Syndrome": (0.75, 0.35), "Acute Coronary Syndrome": (0.70, 0.35), "Pulmonary Embolism": (0.75, 0.35), "Aortic Dissection": (0.70, 0.35), "GERD": (0.90, 0.25), "Musculoskeletal Pain": (0.90, 0.25), "Pericarditis": (0.70, 0.40), "Appendicitis": (0.30, 0.70), "Gastroenteritis": (0.70, 0.45), "Mesenteric Adenitis": (0.50, 0.55), "Kidney Stone": (0.80, 0.35), "Ovarian Torsion": (0.60, 0.50), "Ectopic Pregnancy": (0.75, 0.40), "Migraine": (0.90, 0.25), "Tension Headache": (0.90, 0.25), "Cluster Headache": (0.90, 0.25), "Subarachnoid Hemorrhage": (0.75, 0.35), "Meningitis": (0.20, 0.85), "Brain Tumor": (0.80, 0.30)},
    "leukocytosis": {"Appendicitis": (0.85, 0.60), "Gastroenteritis": (0.40, 0.70), "Mesenteric Adenitis": (0.70, 0.55), "Kidney Stone": (0.30, 0.75), "Ovarian Torsion": (0.50, 0.65), "Ectopic Pregnancy": (0.30, 0.75), "Meningitis": (0.85, 0.55), "Pericarditis": (0.50, 0.65)},
    "normal BMP": {"Bell's Palsy": (0.90, 0.20), "Stroke": (0.75, 0.30), "Brain Tumor": (0.80, 0.25), "Lyme Disease": (0.85, 0.25), "Ramsay Hunt Syndrome": (0.85, 0.25), "Appendicitis": (0.80, 0.25), "Gastroenteritis": (0.60, 0.40), "Mesenteric Adenitis": (0.85, 0.25), "Kidney Stone": (0.70, 0.35), "Ovarian Torsion": (0.85, 0.25), "Ectopic Pregnancy": (0.80, 0.30), "Migraine": (0.90, 0.20), "Tension Headache": (0.90, 0.20), "Cluster Headache": (0.90, 0.20), "Subarachnoid Hemorrhage": (0.80, 0.25), "Meningitis": (0.75, 0.30), "Brain Tumor": (0.85, 0.25)},
    "stress hyperglycemia": {"Acute Coronary Syndrome": (0.60, 0.65), "Pulmonary Embolism": (0.40, 0.70), "Aortic Dissection": (0.50, 0.65), "GERD": (0.10, 0.90), "Musculoskeletal Pain": (0.10, 0.90), "Pericarditis": (0.30, 0.75)},
    "normal inflammatory markers": {"Bell's Palsy": (0.80, 0.40), "Stroke": (0.60, 0.50), "Brain Tumor": (0.50, 0.55), "Lyme Disease": (0.30, 0.70), "Ramsay Hunt Syndrome": (0.60, 0.50), "Migraine": (0.85, 0.35), "Tension Headache": (0.85, 0.35), "Cluster Headache": (0.85, 0.35), "Subarachnoid Hemorrhage": (0.60, 0.50), "Meningitis": (0.10, 0.90), "Brain Tumor": (0.70, 0.40)},
    "elevated inflammatory markers": {"Appendicitis": (0.85, 0.55), "Gastroenteritis": (0.50, 0.60), "Mesenteric Adenitis": (0.75, 0.50), "Kidney Stone": (0.20, 0.80), "Ovarian Torsion": (0.60, 0.55), "Ectopic Pregnancy": (0.40, 0.65), "Meningitis": (0.90, 0.50), "Pericarditis": (0.75, 0.55)},
    "mildly elevated inflammatory markers": {"Acute Coronary Syndrome": (0.65, 0.55), "Pulmonary Embolism": (0.50, 0.60), "Pericarditis": (0.70, 0.50)},

    # Cardiac markers
    "elevated troponin": {"Acute Coronary Syndrome": (0.95, 0.90), "Pulmonary Embolism": (0.30, 0.85), "Aortic Dissection": (0.25, 0.88), "GERD": (0.01, 0.99), "Musculoskeletal Pain": (0.01, 0.99), "Pericarditis": (0.40, 0.80)},
    "normal troponin": {"Acute Coronary Syndrome": (0.05, 0.90), "Pulmonary Embolism": (0.70, 0.85), "Aortic Dissection": (0.75, 0.88), "GERD": (0.99, 0.01), "Musculoskeletal Pain": (0.99, 0.01), "Pericarditis": (0.60, 0.20)},
    "elevated BNP": {"Acute Coronary Syndrome": (0.70, 0.75), "Pulmonary Embolism": (0.60, 0.70), "Aortic Dissection": (0.40, 0.75), "GERD": (0.05, 0.95), "Musculoskeletal Pain": (0.05, 0.95), "Pericarditis": (0.35, 0.80)},
    "normal BNP": {"Acute Coronary Syndrome": (0.30, 0.75), "GERD": (0.95, 0.05), "Musculoskeletal Pain": (0.95, 0.05)},
    "elevated D-dimer": {"Acute Coronary Syndrome": (0.50, 0.60), "Pulmonary Embolism": (0.95, 0.40), "Aortic Dissection": (0.90, 0.45), "GERD": (0.05, 0.95), "Musculoskeletal Pain": (0.05, 0.95), "Pericarditis": (0.40, 0.70)},
    "normal D-dimer": {"Pulmonary Embolism": (0.05, 0.95), "Aortic Dissection": (0.10, 0.90)},
    "ST elevation on ECG": {"Acute Coronary Syndrome": (0.90, 0.95), "Pulmonary Embolism": (0.10, 0.92), "Aortic Dissection": (0.15, 0.90), "GERD": (0.01, 0.99), "Musculoskeletal Pain": (0.01, 0.99), "Pericarditis": (0.30, 0.85)},
    "normal ECG": {"Acute Coronary Syndrome": (0.30, 0.60), "GERD": (0.95, 0.20), "Musculoskeletal Pain": (0.95, 0.20)},
    "reduced EF on echo": {"Acute Coronary Syndrome": (0.70, 0.85), "Pulmonary Embolism": (0.40, 0.80), "Pericarditis": (0.25, 0.85)},
    "normal echo": {"Acute Coronary Syndrome": (0.30, 0.85), "GERD": (0.95, 0.15), "Musculoskeletal Pain": (0.95, 0.15)},

    # Infectious disease
    "negative Lyme serology": {"Bell's Palsy": (0.90, 0.20), "Stroke": (0.95, 0.15), "Brain Tumor": (0.95, 0.15), "Lyme Disease": (0.15, 0.95), "Ramsay Hunt Syndrome": (0.95, 0.15)},
    "negative blood cultures": {"Meningitis": (0.30, 0.80), "Appendicitis": (0.85, 0.30)},
    "normal procalcitonin": {"Meningitis": (0.15, 0.90), "Appendicitis": (0.50, 0.70)},
    "elevated procalcitonin": {"Appendicitis": (0.60, 0.75), "Meningitis": (0.85, 0.70)},

    # Urinalysis
    "normal urinalysis": {"Appendicitis": (0.85, 0.40), "Gastroenteritis": (0.90, 0.30), "Mesenteric Adenitis": (0.90, 0.30), "Kidney Stone": (0.10, 0.95), "Ovarian Torsion": (0.85, 0.35), "Ectopic Pregnancy": (0.80, 0.40)},
    "negative pregnancy test": {"Appendicitis": (0.95, 0.10), "Gastroenteritis": (0.95, 0.10), "Mesenteric Adenitis": (0.95, 0.10), "Kidney Stone": (0.95, 0.10), "Ovarian Torsion": (0.95, 0.10), "Ectopic Pregnancy": (0.01, 0.99)},

    # Imaging - Head
    "normal CT head": {"Bell's Palsy": (0.90, 0.40), "Stroke": (0.40, 0.85), "Brain Tumor": (0.20, 0.90), "Lyme Disease": (0.90, 0.30), "Ramsay Hunt Syndrome": (0.90, 0.30), "Migraine": (0.95, 0.30), "Tension Headache": (0.95, 0.30), "Cluster Headache": (0.95, 0.30), "Subarachnoid Hemorrhage": (0.07, 0.99), "Meningitis": (0.80, 0.50), "Brain Tumor": (0.15, 0.95)},
    "normal brain MRI": {"Bell's Palsy": (0.85, 0.60), "Stroke": (0.05, 0.98), "Brain Tumor": (0.02, 0.99), "Lyme Disease": (0.80, 0.50), "Ramsay Hunt Syndrome": (0.70, 0.55), "Migraine": (0.90, 0.50), "Tension Headache": (0.90, 0.50), "Cluster Headache": (0.85, 0.55), "Subarachnoid Hemorrhage": (0.10, 0.95), "Meningitis": (0.70, 0.60), "Brain Tumor": (0.02, 0.99)},
    "normal CTA head": {"Subarachnoid Hemorrhage": (0.05, 0.98), "Stroke": (0.10, 0.95)},

    # Imaging - Chest
    "normal CXR": {"Acute Coronary Syndrome": (0.80, 0.30), "Pulmonary Embolism": (0.70, 0.40), "Aortic Dissection": (0.20, 0.85), "GERD": (0.95, 0.20), "Musculoskeletal Pain": (0.95, 0.20), "Pericarditis": (0.70, 0.45), "Appendicitis": (0.90, 0.20)},
    "no PE on CT": {"Pulmonary Embolism": (0.02, 0.99), "Acute Coronary Syndrome": (0.90, 0.30)},

    # Imaging - Abdomen
    "CT appendicitis findings": {"Appendicitis": (0.95, 0.95), "Gastroenteritis": (0.05, 0.98), "Mesenteric Adenitis": (0.10, 0.95), "Kidney Stone": (0.02, 0.99), "Ovarian Torsion": (0.03, 0.98), "Ectopic Pregnancy": (0.02, 0.99)},
    "normal CT abdomen": {"Appendicitis": (0.05, 0.95), "Gastroenteritis": (0.85, 0.40), "Kidney Stone": (0.10, 0.95)},
    "normal RUQ US": {"Appendicitis": (0.90, 0.25)},
    "normal pelvic US": {"Ovarian Torsion": (0.10, 0.95), "Ectopic Pregnancy": (0.15, 0.95)},

    # CSF
    "normal CSF": {"Migraine": (0.95, 0.50), "Tension Headache": (0.95, 0.50), "Cluster Headache": (0.95, 0.50), "Subarachnoid Hemorrhage": (0.02, 0.99), "Meningitis": (0.02, 0.99), "Brain Tumor": (0.85, 0.55)},

    # Other
    "normal lipase": {"Appendicitis": (0.95, 0.20), "Gastroenteritis": (0.90, 0.25)},
    "dyslipidemia": {"Acute Coronary Syndrome": (0.75, 0.50)},
    "normal lipids": {"Acute Coronary Syndrome": (0.25, 0.50)},
}

# --- Initialization ---
print("🚀 Starting Comprehensive OSCE Training Application...")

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

# 3. Initialize Vectorizer
print("⚙️ Initializing Semantic Cache...")
vectorizer = HFTextVectorizer(
    model="redis/langcache-embed-v1",
    cache=EmbeddingsCache(redis_client=redis_client, ttl=3600)
)

# 4. Load Differential Diagnosis Database
print(f"📂 Loading differential diagnosis database from {DIFFERENTIAL_CSV}...")
try:
    diff_df = pd.read_csv(DIFFERENTIAL_CSV)
    print(f"   Loaded {len(diff_df)} findings for {diff_df['Diagnosis'].nunique()} diagnoses")
except Exception as e:
    print(f"   ⚠️ Could not load differential database: {e}")
    diff_df = pd.DataFrame()

# --- Differential Diagnosis Engine ---
class DifferentialDiagnosisEngine:
    """
    Bayesian differential diagnosis engine using sensitivity/specificity data
    """

    # Built-in case-specific findings with likelihood ratios
    # Format: finding -> {diagnosis: (sensitivity, specificity)}
    CASE_FINDINGS = {
        # Bell's Palsy differential findings
        "facial weakness": {
            "Bell's Palsy": (0.95, 0.30),      # Very common in Bell's
            "Stroke": (0.60, 0.70),             # Possible in stroke
            "Brain Tumor": (0.40, 0.85),        # Less common
            "Lyme Disease": (0.70, 0.60),       # Can cause facial palsy
            "Ramsay Hunt Syndrome": (0.95, 0.40),  # Always present
        },
        "complete facial palsy": {
            "Bell's Palsy": (0.90, 0.50),      # Upper AND lower face
            "Stroke": (0.20, 0.95),            # Usually spares forehead
            "Brain Tumor": (0.30, 0.90),
            "Lyme Disease": (0.60, 0.70),
            "Ramsay Hunt Syndrome": (0.85, 0.55),
        },
        "forehead sparing": {
            "Bell's Palsy": (0.05, 0.95),      # Bell's affects forehead
            "Stroke": (0.85, 0.40),            # Central lesion spares forehead
            "Brain Tumor": (0.70, 0.50),
            "Lyme Disease": (0.10, 0.90),
            "Ramsay Hunt Syndrome": (0.08, 0.92),
        },
        "sudden onset": {
            "Bell's Palsy": (0.90, 0.30),      # Typically acute
            "Stroke": (0.95, 0.25),            # Very sudden
            "Brain Tumor": (0.10, 0.95),       # Usually gradual
            "Lyme Disease": (0.40, 0.70),
            "Ramsay Hunt Syndrome": (0.75, 0.45),
        },
        "gradual onset": {
            "Bell's Palsy": (0.10, 0.90),
            "Stroke": (0.05, 0.95),
            "Brain Tumor": (0.85, 0.50),       # Gradual progression
            "Lyme Disease": (0.50, 0.60),
            "Ramsay Hunt Syndrome": (0.20, 0.80),
        },
        "rash": {
            "Bell's Palsy": (0.02, 0.98),
            "Stroke": (0.01, 0.99),
            "Brain Tumor": (0.01, 0.99),
            "Lyme Disease": (0.70, 0.85),      # Erythema migrans
            "Ramsay Hunt Syndrome": (0.95, 0.95),  # Vesicular rash in ear
        },
        "ear pain": {
            "Bell's Palsy": (0.30, 0.70),      # Sometimes present
            "Stroke": (0.05, 0.95),
            "Brain Tumor": (0.15, 0.90),
            "Lyme Disease": (0.20, 0.85),
            "Ramsay Hunt Syndrome": (0.90, 0.75),  # Otalgia common
        },
        "taste changes": {
            "Bell's Palsy": (0.60, 0.70),      # Chorda tympani affected
            "Stroke": (0.10, 0.92),
            "Brain Tumor": (0.25, 0.85),
            "Lyme Disease": (0.30, 0.80),
            "Ramsay Hunt Syndrome": (0.70, 0.65),
        },
        "hearing changes": {
            "Bell's Palsy": (0.15, 0.85),
            "Stroke": (0.10, 0.90),
            "Brain Tumor": (0.40, 0.75),       # Acoustic neuroma
            "Lyme Disease": (0.15, 0.88),
            "Ramsay Hunt Syndrome": (0.65, 0.70),  # CN VIII involvement
        },
        "eye closure difficulty": {
            "Bell's Palsy": (0.85, 0.40),
            "Stroke": (0.30, 0.80),
            "Brain Tumor": (0.35, 0.78),
            "Lyme Disease": (0.55, 0.65),
            "Ramsay Hunt Syndrome": (0.80, 0.45),
        },
        "prior history": {
            "Bell's Palsy": (0.10, 0.90),
            "Stroke": (0.25, 0.80),
            "Brain Tumor": (0.05, 0.95),
            "Lyme Disease": (0.05, 0.95),
            "Ramsay Hunt Syndrome": (0.02, 0.98),
        },
        "weakness extremities": {
            "Bell's Palsy": (0.02, 0.98),      # Isolated facial
            "Stroke": (0.70, 0.60),            # Often has other deficits
            "Brain Tumor": (0.50, 0.70),
            "Lyme Disease": (0.15, 0.90),
            "Ramsay Hunt Syndrome": (0.03, 0.97),
        },

        # Chest Pain / ACS differential findings
        "chest pain": {
            "Acute Coronary Syndrome": (0.80, 0.30),
            "Pulmonary Embolism": (0.60, 0.50),
            "GERD": (0.85, 0.20),
            "Musculoskeletal Pain": (0.90, 0.15),
            "Aortic Dissection": (0.90, 0.40),
        },
        "pressure": {
            "Acute Coronary Syndrome": (0.75, 0.55),
            "Pulmonary Embolism": (0.20, 0.80),
            "GERD": (0.40, 0.65),
            "Musculoskeletal Pain": (0.10, 0.90),
            "Aortic Dissection": (0.30, 0.75),
        },
        "radiating to arm": {
            "Acute Coronary Syndrome": (0.40, 0.85),
            "Pulmonary Embolism": (0.05, 0.95),
            "GERD": (0.05, 0.95),
            "Musculoskeletal Pain": (0.15, 0.88),
            "Aortic Dissection": (0.15, 0.88),
        },
        "radiating to jaw": {
            "Acute Coronary Syndrome": (0.25, 0.90),
            "Pulmonary Embolism": (0.02, 0.98),
            "GERD": (0.05, 0.95),
            "Musculoskeletal Pain": (0.02, 0.98),
            "Aortic Dissection": (0.10, 0.92),
        },
        "radiating to back": {
            "Acute Coronary Syndrome": (0.15, 0.85),
            "Pulmonary Embolism": (0.10, 0.90),
            "GERD": (0.10, 0.90),
            "Musculoskeletal Pain": (0.40, 0.65),
            "Aortic Dissection": (0.85, 0.80),  # Classic for dissection
        },
        "diaphoresis": {
            "Acute Coronary Syndrome": (0.55, 0.75),
            "Pulmonary Embolism": (0.30, 0.80),
            "GERD": (0.05, 0.95),
            "Musculoskeletal Pain": (0.05, 0.95),
            "Aortic Dissection": (0.50, 0.75),
        },
        "shortness of breath": {
            "Acute Coronary Syndrome": (0.50, 0.60),
            "Pulmonary Embolism": (0.85, 0.45),
            "GERD": (0.15, 0.85),
            "Musculoskeletal Pain": (0.10, 0.90),
            "Aortic Dissection": (0.40, 0.70),
        },
        "nausea": {
            "Acute Coronary Syndrome": (0.45, 0.65),
            "Pulmonary Embolism": (0.25, 0.80),
            "GERD": (0.60, 0.50),
            "Musculoskeletal Pain": (0.05, 0.95),
            "Aortic Dissection": (0.35, 0.75),
        },
        "hypertension": {
            "Acute Coronary Syndrome": (0.50, 0.50),
            "Pulmonary Embolism": (0.20, 0.75),
            "GERD": (0.15, 0.80),
            "Musculoskeletal Pain": (0.15, 0.80),
            "Aortic Dissection": (0.70, 0.55),
        },
        "diabetes": {
            "Acute Coronary Syndrome": (0.35, 0.70),
            "Pulmonary Embolism": (0.15, 0.82),
            "GERD": (0.12, 0.85),
            "Musculoskeletal Pain": (0.12, 0.85),
            "Aortic Dissection": (0.20, 0.78),
        },
        "smoking": {
            "Acute Coronary Syndrome": (0.45, 0.60),
            "Pulmonary Embolism": (0.25, 0.70),
            "GERD": (0.30, 0.65),
            "Musculoskeletal Pain": (0.20, 0.75),
            "Aortic Dissection": (0.35, 0.65),
        },
        "prior MI": {
            "Acute Coronary Syndrome": (0.30, 0.90),
            "Pulmonary Embolism": (0.10, 0.92),
            "GERD": (0.05, 0.95),
            "Musculoskeletal Pain": (0.05, 0.95),
            "Aortic Dissection": (0.15, 0.90),
        },
        "family history CAD": {
            "Acute Coronary Syndrome": (0.40, 0.65),
            "Pulmonary Embolism": (0.15, 0.80),
            "GERD": (0.10, 0.85),
            "Musculoskeletal Pain": (0.10, 0.85),
            "Aortic Dissection": (0.25, 0.75),
        },

        # Appendicitis differential findings
        "RLQ pain": {
            "Appendicitis": (0.85, 0.70),
            "Gastroenteritis": (0.20, 0.85),
            "Mesenteric Adenitis": (0.60, 0.65),
            "Kidney Stone": (0.30, 0.80),
            "Ovarian Torsion": (0.50, 0.75),
        },
        "periumbilical": {
            "Appendicitis": (0.60, 0.75),      # Classic early location
            "Gastroenteritis": (0.70, 0.45),
            "Mesenteric Adenitis": (0.55, 0.60),
            "Kidney Stone": (0.15, 0.90),
            "Ovarian Torsion": (0.20, 0.85),
        },
        "pain migration": {
            "Appendicitis": (0.80, 0.85),      # Classic migration pattern
            "Gastroenteritis": (0.10, 0.95),
            "Mesenteric Adenitis": (0.30, 0.80),
            "Kidney Stone": (0.25, 0.85),
            "Ovarian Torsion": (0.15, 0.90),
        },
        "rebound tenderness": {
            "Appendicitis": (0.75, 0.85),
            "Gastroenteritis": (0.10, 0.95),
            "Mesenteric Adenitis": (0.25, 0.90),
            "Kidney Stone": (0.10, 0.95),
            "Ovarian Torsion": (0.40, 0.80),
        },
        "anorexia": {
            "Appendicitis": (0.85, 0.65),      # Almost universal
            "Gastroenteritis": (0.70, 0.50),
            "Mesenteric Adenitis": (0.60, 0.55),
            "Kidney Stone": (0.40, 0.70),
            "Ovarian Torsion": (0.50, 0.65),
        },
        "fever": {
            "Appendicitis": (0.50, 0.70),
            "Gastroenteritis": (0.60, 0.55),
            "Mesenteric Adenitis": (0.70, 0.50),
            "Kidney Stone": (0.15, 0.90),
            "Ovarian Torsion": (0.20, 0.85),
        },
        "vomiting": {
            "Appendicitis": (0.60, 0.55),
            "Gastroenteritis": (0.80, 0.35),
            "Mesenteric Adenitis": (0.55, 0.55),
            "Kidney Stone": (0.70, 0.45),
            "Ovarian Torsion": (0.65, 0.50),
        },

        # Migraine differential findings
        "throbbing": {
            "Migraine": (0.75, 0.70),
            "Tension Headache": (0.15, 0.90),
            "Cluster Headache": (0.60, 0.65),
            "Subarachnoid Hemorrhage": (0.30, 0.80),
            "Meningitis": (0.40, 0.75),
        },
        "unilateral headache": {
            "Migraine": (0.70, 0.60),
            "Tension Headache": (0.20, 0.85),
            "Cluster Headache": (0.95, 0.70),
            "Subarachnoid Hemorrhage": (0.30, 0.75),
            "Meningitis": (0.25, 0.80),
        },
        "photophobia": {
            "Migraine": (0.80, 0.75),
            "Tension Headache": (0.20, 0.90),
            "Cluster Headache": (0.40, 0.80),
            "Subarachnoid Hemorrhage": (0.50, 0.70),
            "Meningitis": (0.85, 0.65),
        },
        "phonophobia": {
            "Migraine": (0.75, 0.80),
            "Tension Headache": (0.25, 0.88),
            "Cluster Headache": (0.30, 0.85),
            "Subarachnoid Hemorrhage": (0.35, 0.80),
            "Meningitis": (0.60, 0.70),
        },
        "worst headache": {
            "Migraine": (0.10, 0.85),
            "Tension Headache": (0.02, 0.98),
            "Cluster Headache": (0.20, 0.85),
            "Subarachnoid Hemorrhage": (0.90, 0.80),
            "Meningitis": (0.50, 0.70),
        },
        "thunderclap": {
            "Migraine": (0.05, 0.95),
            "Tension Headache": (0.01, 0.99),
            "Cluster Headache": (0.10, 0.92),
            "Subarachnoid Hemorrhage": (0.85, 0.90),
            "Meningitis": (0.20, 0.88),
        },
        "neck stiffness": {
            "Migraine": (0.25, 0.80),
            "Tension Headache": (0.35, 0.75),
            "Cluster Headache": (0.10, 0.92),
            "Subarachnoid Hemorrhage": (0.70, 0.75),
            "Meningitis": (0.85, 0.80),
        },
        "severe pain": {
            "Migraine": (0.70, 0.50),
            "Tension Headache": (0.15, 0.85),
            "Cluster Headache": (0.95, 0.55),
            "Subarachnoid Hemorrhage": (0.90, 0.50),
            "Meningitis": (0.60, 0.60),
        },
    }

    def __init__(self, diff_database):
        self.diff_df = diff_database
        self.diagnosis_findings = self._build_diagnosis_index()

    def _build_diagnosis_index(self):
        """Build an index of findings for each diagnosis"""
        index = defaultdict(list)
        for _, row in self.diff_df.iterrows():
            diagnosis = row['Diagnosis']
            finding = row['Finding']
            sensitivity = self._parse_percentage(row.get('Sensitivity', ''))
            specificity = self._parse_percentage(row.get('Specificity', ''))
            index[diagnosis].append({
                'finding': finding,
                'sensitivity': sensitivity,
                'specificity': specificity,
                'comments': row.get('Comments', '')
            })
        return dict(index)

    def _parse_percentage(self, value):
        """Parse percentage string to float"""
        if pd.isna(value) or value == '':
            return None
        try:
            return float(str(value).replace('%', '')) / 100
        except:
            return None

    def get_relevant_findings(self, diagnosis):
        """Get all findings for a diagnosis"""
        return self.diagnosis_findings.get(diagnosis, [])

    def calculate_likelihood_ratio(self, sensitivity, specificity, finding_present=True):
        """Calculate positive or negative likelihood ratio"""
        if sensitivity is None or specificity is None:
            return 1.0  # Neutral if no data

        if finding_present:
            # Positive LR = sensitivity / (1 - specificity)
            if specificity == 1:
                return 10.0  # Cap at 10
            return sensitivity / (1 - specificity) if (1 - specificity) > 0 else 10.0
        else:
            # Negative LR = (1 - sensitivity) / specificity
            if specificity == 0:
                return 1.0
            return (1 - sensitivity) / specificity if specificity > 0 else 1.0

    def update_probabilities(self, prior_probs, finding, finding_present=True):
        """
        Update diagnosis probabilities based on a finding using Bayes' theorem.
        First checks built-in CASE_FINDINGS, then falls back to external database.
        """
        updated_probs = {}
        finding_lower = finding.lower()

        for diagnosis, prior in prior_probs.items():
            lr = 1.0  # Default: neutral

            # First, check the built-in CASE_FINDINGS
            if finding_lower in self.CASE_FINDINGS:
                finding_data = self.CASE_FINDINGS[finding_lower]
                if diagnosis in finding_data:
                    sensitivity, specificity = finding_data[diagnosis]
                    lr = self.calculate_likelihood_ratio(sensitivity, specificity, finding_present)

            # If not found in built-in data, try external database
            if lr == 1.0:
                findings_data = self.diagnosis_findings.get(diagnosis, [])
                for f in findings_data:
                    if finding_lower in f['finding'].lower() or f['finding'].lower() in finding_lower:
                        if f['sensitivity'] is not None and f['specificity'] is not None:
                            lr = self.calculate_likelihood_ratio(
                                f['sensitivity'],
                                f['specificity'],
                                finding_present
                            )
                        break

            # Convert prior to odds, multiply by LR, convert back to probability
            prior_odds = prior / (1 - prior) if prior < 1 else 100
            posterior_odds = prior_odds * lr
            updated_probs[diagnosis] = posterior_odds / (1 + posterior_odds)

        # Normalize probabilities to sum to 1
        total = sum(updated_probs.values())
        if total > 0:
            updated_probs = {k: v/total for k, v in updated_probs.items()}

        return updated_probs

    def extract_findings_from_text(self, question, response):
        """
        Extract clinical findings from question/response pair
        Returns list of (finding, present) tuples
        """
        findings = []
        text = (question + " " + response).lower()

        # Expanded finding patterns with more patient language variations
        finding_patterns = {
            # Pain characteristics
            "chest pain": "chest" in text and ("pain" in text or "hurt" in text or "pressure" in text),
            "substernal": "substernal" in text or "behind my breastbone" in text or "middle of my chest" in text,
            "radiating to arm": "arm" in text and ("radiat" in text or "goes" in text or "spread" in text or "down" in text or "heavy" in text or "tingly" in text),
            "radiating to jaw": "jaw" in text and ("radiat" in text or "goes" in text or "up to" in text),
            "radiating to back": "back" in text and ("radiat" in text or "goes" in text or "spread" in text or "shoulder blade" in text),
            "pressure": "pressure" in text or "heavy" in text or "elephant" in text or "squeezing" in text or "squeeze" in text or "tight" in text,
            "sharp pain": "sharp" in text or "stabbing" in text or "poking" in text,
            "throbbing": "throbbing" in text or "pounding" in text or "pulsating" in text or "beating" in text or "heartbeat" in text,
            "severe pain": ("9" in text or "10" in text or "8" in text or "worst" in text or "terrible" in text or "real bad" in text or "killing" in text) and ("pain" in text or "hurt" in text or "headache" in text),

            # Location
            "RLQ pain": "right" in text and ("lower" in text or "side" in text) and ("pain" in text or "hurt" in text or "tender" in text),
            "periumbilical": "belly button" in text or "umbilical" in text or "around my belly" in text,
            "unilateral headache": ("one side" in text or "left side" in text or "right side" in text) and ("head" in text or "temple" in text),
            "pain migration": ("move" in text or "started" in text) and ("then" in text or "now" in text) and "pain" in text,

            # Associated symptoms
            "nausea": "nausea" in text or "nauseous" in text or "sick to my stomach" in text or "queasy" in text or "feel sick" in text,
            "vomiting": "vomit" in text or "threw up" in text or "throw up" in text or "puked" in text,
            "diaphoresis": "sweat" in text or "soaked" in text or "perspir" in text,
            "fever": "fever" in text or "temperature" in text or "hot" in text or "chills" in text or "shaking" in text,
            "photophobia": "light" in text and ("bother" in text or "hurt" in text or "worse" in text or "killing" in text or "can't" in text or "sunglasses" in text),
            "phonophobia": ("sound" in text or "noise" in text or "loud" in text) and ("bother" in text or "hurt" in text or "worse" in text),
            "shortness of breath": "breath" in text or "breathing" in text or "can't catch" in text or "air" in text,
            "dyspnea": "short of breath" in text or "can't breathe" in text or "hard to breathe" in text,
            "anorexia": ("appetite" in text or "eat" in text or "food" in text) and ("no" in text or "don't" in text or "can't" in text or "lost" in text),
            "lightheaded": "dizzy" in text or "lightheaded" in text or "faint" in text or "pass out" in text,
            "palpitations": "racing" in text or "pounding" in text or "palpitation" in text or "heart" in text and "fast" in text,

            # Physical exam findings
            "facial weakness": ("face" in text or "mouth" in text or "eye" in text) and ("droop" in text or "weak" in text or "won't move" in text or "can't close" in text or "can't smile" in text),
            "forehead sparing": "forehead" in text and ("move" in text or "raise" in text or "wrinkle" in text),
            "complete facial palsy": ("whole" in text or "entire" in text or "upper" in text and "lower" in text) and "face" in text,
            "rebound tenderness": ("rebound" in text or "let go" in text or "release" in text) and ("worse" in text or "hurt" in text or "ow" in text),
            "guarding": "guard" in text or "tense" in text or "won't let" in text,
            "mcburney's point": "mcburney" in text or ("right" in text and "tender" in text and ("point" in text or "spot" in text)),

            # Timing/Onset
            "sudden onset": "sudden" in text or "all of a sudden" in text or "out of nowhere" in text or "woke up" in text,
            "gradual onset": "gradual" in text or "getting worse" in text or "slowly" in text or "over time" in text,
            "acute": ("hour" in text or "today" in text or "this morning" in text or "yesterday" in text) and ("start" in text or "began" in text),

            # History/Risk factors
            "prior history": ("before" in text or "history" in text or "in the past" in text or "years" in text or "always" in text) and ("same" in text or "similar" in text or "get" in text),
            "hypertension": "blood pressure" in text or "hypertension" in text or "bp" in text,
            "diabetes": "diabet" in text or "sugar" in text or "insulin" in text or "metformin" in text,
            "smoking": "smok" in text or "cigarette" in text or "pack" in text,
            "family history CAD": "family" in text and ("heart" in text or "attack" in text or "died" in text),
            "prior MI": ("heart attack" in text or "stent" in text or "bypass" in text) and ("before" in text or "had" in text or "years" in text),

            # Red flags
            "worst headache": "worst" in text and ("headache" in text or "head" in text),
            "thunderclap": "thunderclap" in text or ("sudden" in text and "worst" in text),
            "neck stiffness": "neck" in text and ("stiff" in text or "sore" in text),
            "rash": "rash" in text or "vesicle" in text or "blister" in text,
            "weakness extremities": ("arm" in text or "leg" in text or "hand" in text or "foot" in text) and ("weak" in text or "numb" in text or "tingle" in text),

            # Neurologic
            "eye closure difficulty": "eye" in text and ("close" in text or "shut" in text or "blink" in text) and ("can't" in text or "hard" in text or "won't" in text),
            "taste changes": "taste" in text and ("change" in text or "different" in text or "funny" in text or "metal" in text),
            "hearing changes": "hear" in text and ("change" in text or "different" in text or "muffle" in text or "ring" in text),
            "ear pain": "ear" in text and ("pain" in text or "hurt" in text or "ache" in text),
        }

        for finding, present in finding_patterns.items():
            if present:
                findings.append((finding, True))

        return findings

    def get_suggested_questions(self, current_differentials, asked_findings, case_id=None, question_count=0):
        """
        Suggest patient-appropriate interview questions prioritized by expected information gain.
        Balances discriminating power with appropriate interview phase progression.
        """
        # Patient-appropriate interview questions with expected info gain scores
        # info_gain: how much this question typically narrows differential (0-1 scale)
        # discriminates: which diagnoses this question helps distinguish between
        INTERVIEW_QUESTIONS = {
            # Chief Complaint / HPI - essential early questions
            "opening": [
                {"question": "What brings you in today?", "category": "Chief Complaint", "phase": 1, "info_gain": 0.3, "discriminates": ["all"]},
                {"question": "Can you tell me more about what's been bothering you?", "category": "Chief Complaint", "phase": 1, "info_gain": 0.25, "discriminates": ["all"]},
                {"question": "When did this first start?", "category": "Onset", "phase": 2, "info_gain": 0.35, "discriminates": ["all"]},
                {"question": "How long have you had these symptoms?", "category": "Duration", "phase": 2, "info_gain": 0.3, "discriminates": ["all"]},
            ],
            # Pain characterization (OPQRST) - high info gain for pain cases
            "pain": [
                {"question": "Can you describe the pain? Is it sharp, dull, burning, or pressure-like?", "category": "Quality", "phase": 3, "info_gain": 0.6, "discriminates": ["Acute Coronary Syndrome", "Musculoskeletal Pain", "GERD", "Migraine", "Tension Headache"]},
                {"question": "Does the pain go anywhere else, like your arm, back, or jaw?", "category": "Radiation", "phase": 3, "info_gain": 0.7, "discriminates": ["Acute Coronary Syndrome", "Aortic Dissection", "Musculoskeletal Pain"]},
                {"question": "On a scale of 1-10, how severe is the pain?", "category": "Severity", "phase": 3, "info_gain": 0.2, "discriminates": ["all"]},
                {"question": "What makes the pain better or worse?", "category": "Modifying factors", "phase": 3, "info_gain": 0.5, "discriminates": ["Acute Coronary Syndrome", "GERD", "Musculoskeletal Pain", "Migraine"]},
                {"question": "Is the pain constant or does it come and go?", "category": "Timing", "phase": 3, "info_gain": 0.4, "discriminates": ["Acute Coronary Syndrome", "Appendicitis", "Kidney Stone"]},
                {"question": "Where exactly is the pain? Can you point to it?", "category": "Location", "phase": 3, "info_gain": 0.55, "discriminates": ["Appendicitis", "Acute Coronary Syndrome", "Migraine"]},
                {"question": "Did the pain start somewhere else and move?", "category": "Migration", "phase": 3, "info_gain": 0.75, "discriminates": ["Appendicitis", "Gastroenteritis", "Kidney Stone"]},
            ],
            # Associated symptoms - moderate to high info gain
            "associated": [
                {"question": "Have you had any nausea or vomiting?", "category": "GI symptoms", "phase": 4, "info_gain": 0.45, "discriminates": ["Acute Coronary Syndrome", "Appendicitis", "Migraine", "Meningitis"]},
                {"question": "Any shortness of breath?", "category": "Respiratory", "phase": 4, "info_gain": 0.6, "discriminates": ["Acute Coronary Syndrome", "Pulmonary Embolism", "Aortic Dissection"]},
                {"question": "Have you been sweating more than usual?", "category": "Autonomic", "phase": 4, "info_gain": 0.55, "discriminates": ["Acute Coronary Syndrome", "Pulmonary Embolism"]},
                {"question": "Any fever or chills?", "category": "Constitutional", "phase": 4, "info_gain": 0.5, "discriminates": ["Appendicitis", "Meningitis", "Pericarditis"]},
                {"question": "Have you noticed any dizziness or lightheadedness?", "category": "Neurologic", "phase": 4, "info_gain": 0.4, "discriminates": ["Acute Coronary Syndrome", "Stroke"]},
                {"question": "Does light or sound bother you?", "category": "Sensory", "phase": 4, "info_gain": 0.65, "discriminates": ["Migraine", "Tension Headache", "Meningitis"]},
                {"question": "Have you lost your appetite?", "category": "Anorexia", "phase": 4, "info_gain": 0.5, "discriminates": ["Appendicitis", "Gastroenteritis"]},
            ],
            # Neurologic - high info gain for neuro cases
            "neuro": [
                {"question": "Any weakness in your arms or legs?", "category": "Motor", "phase": 4, "info_gain": 0.7, "discriminates": ["Stroke", "Bell's Palsy", "Brain Tumor"]},
                {"question": "Any numbness or tingling?", "category": "Sensory", "phase": 4, "info_gain": 0.5, "discriminates": ["Stroke", "Bell's Palsy"]},
                {"question": "Can you smile for me and show your teeth?", "category": "Cranial nerves", "phase": 5, "info_gain": 0.8, "discriminates": ["Bell's Palsy", "Stroke", "Brain Tumor"]},
                {"question": "Can you close your eyes tightly?", "category": "Cranial nerves", "phase": 5, "info_gain": 0.75, "discriminates": ["Bell's Palsy", "Stroke"]},
                {"question": "Can you raise your eyebrows?", "category": "Cranial nerves", "phase": 5, "info_gain": 0.85, "discriminates": ["Bell's Palsy", "Stroke"]},
                {"question": "Any trouble speaking or understanding speech?", "category": "Speech", "phase": 4, "info_gain": 0.7, "discriminates": ["Stroke", "Bell's Palsy"]},
            ],
            # Abdominal - high info gain for surgical abdomen
            "abdominal": [
                {"question": "Have you had any changes in your appetite?", "category": "GI", "phase": 4, "info_gain": 0.5, "discriminates": ["Appendicitis", "Gastroenteritis"]},
                {"question": "Does it hurt when you move around or cough?", "category": "Peritoneal signs", "phase": 5, "info_gain": 0.7, "discriminates": ["Appendicitis", "Gastroenteritis", "Kidney Stone"]},
                {"question": "I'm going to press on your belly - tell me where it hurts.", "category": "Abdominal exam", "phase": 5, "info_gain": 0.65, "discriminates": ["Appendicitis", "Gastroenteritis"]},
                {"question": "Does it hurt when I let go?", "category": "Rebound", "phase": 5, "info_gain": 0.8, "discriminates": ["Appendicitis", "Gastroenteritis", "Mesenteric Adenitis"]},
                {"question": "Any blood in your stool?", "category": "GI Red Flag", "phase": 4, "info_gain": 0.4, "discriminates": ["all"]},
            ],
            # Cardiac - high info gain for cardiac differentials
            "cardiac": [
                {"question": "Have you ever had heart problems before?", "category": "Cardiac history", "phase": 6, "info_gain": 0.55, "discriminates": ["Acute Coronary Syndrome", "Pericarditis"]},
                {"question": "Any palpitations or racing heart?", "category": "Arrhythmia", "phase": 4, "info_gain": 0.45, "discriminates": ["Acute Coronary Syndrome", "Pulmonary Embolism"]},
                {"question": "Does the pain get worse with exertion?", "category": "Exertional", "phase": 3, "info_gain": 0.6, "discriminates": ["Acute Coronary Syndrome", "Musculoskeletal Pain"]},
                {"question": "Does rest make it better?", "category": "Rest angina", "phase": 3, "info_gain": 0.55, "discriminates": ["Acute Coronary Syndrome", "Musculoskeletal Pain"]},
            ],
            # Risk factors - moderate info gain, important for pre-test probability
            "risk_factors": [
                {"question": "Do you smoke or have you ever smoked?", "category": "Smoking", "phase": 6, "info_gain": 0.4, "discriminates": ["Acute Coronary Syndrome", "Pulmonary Embolism"]},
                {"question": "Do you have high blood pressure?", "category": "Hypertension", "phase": 6, "info_gain": 0.35, "discriminates": ["Acute Coronary Syndrome", "Stroke"]},
                {"question": "Are you diabetic?", "category": "Diabetes", "phase": 6, "info_gain": 0.4, "discriminates": ["Acute Coronary Syndrome"]},
                {"question": "Does anyone in your family have heart disease?", "category": "Family history", "phase": 6, "info_gain": 0.35, "discriminates": ["Acute Coronary Syndrome"]},
                {"question": "Have you had any recent illnesses or infections?", "category": "Recent illness", "phase": 6, "info_gain": 0.45, "discriminates": ["Bell's Palsy", "Ramsay Hunt Syndrome", "Lyme Disease"]},
            ],
            # Red flags - VERY high info gain, critical safety questions
            "red_flags": [
                {"question": "Is this the worst headache of your life?", "category": "SAH screen", "phase": 5, "info_gain": 0.9, "discriminates": ["Subarachnoid Hemorrhage", "Migraine", "Tension Headache"]},
                {"question": "Did it come on suddenly like a thunderclap?", "category": "Thunderclap", "phase": 5, "info_gain": 0.85, "discriminates": ["Subarachnoid Hemorrhage", "Migraine"]},
                {"question": "Any neck stiffness?", "category": "Meningitis screen", "phase": 5, "info_gain": 0.75, "discriminates": ["Meningitis", "Subarachnoid Hemorrhage", "Migraine"]},
                {"question": "Any rash, especially around your ear?", "category": "Ramsay Hunt", "phase": 5, "info_gain": 0.8, "discriminates": ["Ramsay Hunt Syndrome", "Bell's Palsy"]},
                {"question": "Any weakness in your arms or legs on one side?", "category": "Stroke screen", "phase": 5, "info_gain": 0.85, "discriminates": ["Stroke", "Bell's Palsy", "Brain Tumor"]},
            ],
            # Physical exam requests
            "physical_exam": [
                {"question": "Let me check your blood pressure.", "category": "Vitals", "phase": 5, "info_gain": 0.3, "discriminates": ["all"]},
                {"question": "Can you take a deep breath for me?", "category": "Respiratory exam", "phase": 5, "info_gain": 0.35, "discriminates": ["Pulmonary Embolism", "Pericarditis"]},
                {"question": "Can you walk for me?", "category": "Gait", "phase": 5, "info_gain": 0.4, "discriminates": ["Appendicitis", "Stroke"]},
            ],
        }

        # Map cases to relevant question categories
        CASE_QUESTION_MAP = {
            "bells_palsy": ["opening", "neuro", "associated", "red_flags", "risk_factors"],
            "chest_pain": ["opening", "pain", "cardiac", "associated", "risk_factors", "physical_exam"],
            "appendicitis": ["opening", "pain", "abdominal", "associated", "physical_exam"],
            "migraine": ["opening", "pain", "neuro", "associated", "red_flags", "risk_factors"],
        }

        asked_lower = [a.lower() for a in asked_findings]

        # Get relevant categories for this case
        categories = CASE_QUESTION_MAP.get(case_id, ["opening", "pain", "associated"])

        # Determine current interview phase based on question count
        if question_count == 0:
            target_phase = 1
        elif question_count < 2:
            target_phase = 2
        elif question_count < 5:
            target_phase = 3
        elif question_count < 8:
            target_phase = 4
        else:
            target_phase = 5

        # Collect all candidate questions
        candidates = []
        for cat in categories:
            questions = INTERVIEW_QUESTIONS.get(cat, [])
            for q in questions:
                # Check if we've already asked something similar
                q_words = set(q['question'].lower().split())
                already_asked = any(
                    len(q_words.intersection(set(asked.split()))) > 3
                    for asked in asked_lower
                )
                if not already_asked:
                    # Calculate priority score combining info gain and phase appropriateness
                    phase_diff = abs(q['phase'] - target_phase)

                    # Phase penalty: questions too far from current phase get penalized
                    if phase_diff == 0:
                        phase_multiplier = 1.0
                    elif phase_diff == 1:
                        phase_multiplier = 0.85
                    elif phase_diff == 2:
                        phase_multiplier = 0.6
                    else:
                        phase_multiplier = 0.3

                    # Boost opening questions heavily in early interview
                    if question_count < 2 and q['phase'] <= 2:
                        phase_multiplier = 1.2

                    # Calculate relevance to current differentials
                    differential_relevance = 0.5  # default
                    if current_differentials and q.get('discriminates'):
                        for diag in current_differentials.keys():
                            if diag in q['discriminates'] or 'all' in q['discriminates']:
                                differential_relevance = max(differential_relevance, current_differentials.get(diag, 0.5))

                    # Final priority score
                    priority = q['info_gain'] * phase_multiplier * (0.5 + differential_relevance)

                    candidates.append({
                        'question': q['question'],
                        'category': q['category'],
                        'phase': q['phase'],
                        'info_gain': q['info_gain'],
                        'priority': priority,
                        'rationale': f"Info Gain: {q['info_gain']*100:.0f}% | Phase {q['phase']}: {q['category']}"
                    })

        # Sort by priority (highest first)
        candidates.sort(key=lambda x: x['priority'], reverse=True)

        return candidates[:6]

# Initialize differential engine
diff_engine = DifferentialDiagnosisEngine(diff_df)
print("✅ Differential diagnosis engine initialized")


# --- Sensitivity/Specificity Plot Generator ---
def generate_sens_spec_plot(diagnosis, findings_data, current_probability):
    """
    Generate a sensitivity vs specificity plot for a diagnosis.
    Similar to ROC space visualization showing where each finding falls.

    Args:
        diagnosis: Name of the diagnosis
        findings_data: List of dicts with 'finding', 'sensitivity', 'specificity', 'present'
        current_probability: Current posterior probability for this diagnosis

    Returns:
        matplotlib figure as base64 encoded image
    """
    fig, ax = plt.subplots(1, 1, figsize=(8, 6))

    # Set up the plot area (ROC space)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel('1 - Specificity (False Positive Rate)', fontsize=11)
    ax.set_ylabel('Sensitivity (True Positive Rate)', fontsize=11)
    ax.set_title(f'Sensitivity vs Specificity Plot\n{diagnosis} (Current Probability: {current_probability*100:.1f}%)', fontsize=12, fontweight='bold')

    # Add diagonal line (line of no discrimination)
    ax.plot([0, 1], [0, 1], 'k--', alpha=0.3, label='No discrimination')

    # Add grid
    ax.grid(True, alpha=0.3)

    # Color zones for interpretation
    # Upper left = good discriminator (high sens, high spec)
    ax.fill_between([0, 0.3], [0.7, 0.7], [1, 1], alpha=0.1, color='green', label='Strong discriminator')
    ax.fill_between([0.7, 1], [0, 0], [0.3, 0.3], alpha=0.1, color='red', label='Poor discriminator')

    if findings_data:
        # Plot each finding
        colors = {'present': 'green', 'absent': 'red', 'unknown': 'blue'}
        markers = {'present': 'o', 'absent': 'x', 'unknown': 's'}

        for i, f in enumerate(findings_data):
            sens = f.get('sensitivity', 0.5)
            spec = f.get('specificity', 0.5)
            status = f.get('status', 'unknown')
            finding_name = f.get('finding', f'Finding {i+1}')

            # In ROC space: x = 1 - specificity, y = sensitivity
            x = 1 - spec
            y = sens

            color = colors.get(status, 'blue')
            marker = markers.get(status, 's')

            ax.scatter(x, y, c=color, marker=marker, s=100, edgecolors='black', linewidths=1, zorder=5)

            # Add label with slight offset
            ax.annotate(finding_name[:20], (x, y), textcoords="offset points",
                       xytext=(5, 5), ha='left', fontsize=8, alpha=0.8)

        # Add legend for finding status
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], marker='o', color='w', markerfacecolor='green', markersize=10, label='Present'),
            Line2D([0], [0], marker='x', color='red', markersize=10, label='Absent', markeredgewidth=2),
            Line2D([0], [0], marker='s', color='w', markerfacecolor='blue', markersize=10, label='Unknown'),
        ]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=9)
    else:
        ax.text(0.5, 0.5, 'No findings data available\nfor this diagnosis',
                ha='center', va='center', fontsize=12, alpha=0.5)

    # Add interpretation guide
    ax.text(0.02, 0.98, 'Upper-left:\nBest discriminators', fontsize=8,
            transform=ax.transAxes, va='top', ha='left', alpha=0.6)
    ax.text(0.98, 0.02, 'Lower-right:\nPoor discriminators', fontsize=8,
            transform=ax.transAxes, va='bottom', ha='right', alpha=0.6)

    plt.tight_layout()

    # Convert to PIL Image for Gradio compatibility
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
    buf.seek(0)
    pil_image = Image.open(buf).copy()  # Copy to detach from buffer
    plt.close(fig)
    buf.close()

    return pil_image


# --- Clinical Relevancy Analyzer ---
class ClinicalRelevancyAnalyzer:
    """
    Analyzes clinical relevancy of questions and compares to example expert patterns.
    NOTE: Expert data is LLM-generated for demonstration purposes only.
    """

    # Example expert question sequences (LLM-generated, not real expert data)
    # These represent a reasonable clinical approach but are NOT validated expert patterns
    EXAMPLE_EXPERT_SEQUENCES = {
        "bells_palsy": [
            {"phase": 1, "question": "What brings you in today?", "category": "Chief Complaint", "info_value": 0.1},
            {"phase": 2, "question": "When did you first notice the facial weakness?", "category": "Onset", "info_value": 0.15},
            {"phase": 2, "question": "Did it come on suddenly or gradually?", "category": "Progression", "info_value": 0.12},
            {"phase": 3, "question": "Can you close your eye on the affected side?", "category": "Physical Exam", "info_value": 0.18},
            {"phase": 3, "question": "Can you raise your eyebrows?", "category": "Physical Exam", "info_value": 0.15},
            {"phase": 4, "question": "Any pain around your ear?", "category": "Associated Symptoms", "info_value": 0.12},
            {"phase": 4, "question": "Any changes in taste or hearing?", "category": "Associated Symptoms", "info_value": 0.10},
            {"phase": 5, "question": "Any rash, especially around your ear?", "category": "Red Flags", "info_value": 0.20},
            {"phase": 5, "question": "Any weakness in your arms or legs?", "category": "Red Flags", "info_value": 0.22},
            {"phase": 6, "question": "Have you had any recent illnesses?", "category": "Risk Factors", "info_value": 0.08},
        ],
        "chest_pain": [
            {"phase": 1, "question": "What brings you in today?", "category": "Chief Complaint", "info_value": 0.1},
            {"phase": 2, "question": "When did the chest pain start?", "category": "Onset", "info_value": 0.12},
            {"phase": 3, "question": "Can you describe the pain - sharp, dull, pressure?", "category": "Quality", "info_value": 0.18},
            {"phase": 3, "question": "Does the pain go anywhere else?", "category": "Radiation", "info_value": 0.20},
            {"phase": 3, "question": "On a scale of 1-10, how bad is it?", "category": "Severity", "info_value": 0.08},
            {"phase": 4, "question": "Any shortness of breath?", "category": "Associated", "info_value": 0.15},
            {"phase": 4, "question": "Any sweating or nausea?", "category": "Associated", "info_value": 0.18},
            {"phase": 5, "question": "Do you have high blood pressure or diabetes?", "category": "Risk Factors", "info_value": 0.12},
            {"phase": 5, "question": "Do you smoke?", "category": "Risk Factors", "info_value": 0.10},
            {"phase": 6, "question": "Any family history of heart disease?", "category": "Family History", "info_value": 0.10},
        ],
        "appendicitis": [
            {"phase": 1, "question": "What brings you in today?", "category": "Chief Complaint", "info_value": 0.1},
            {"phase": 2, "question": "When did the pain start?", "category": "Onset", "info_value": 0.12},
            {"phase": 3, "question": "Where exactly does it hurt?", "category": "Location", "info_value": 0.15},
            {"phase": 3, "question": "Did the pain start somewhere else and move?", "category": "Migration", "info_value": 0.22},
            {"phase": 4, "question": "Any nausea or vomiting?", "category": "Associated", "info_value": 0.12},
            {"phase": 4, "question": "Have you had any appetite?", "category": "Anorexia", "info_value": 0.15},
            {"phase": 4, "question": "Any fever?", "category": "Constitutional", "info_value": 0.10},
            {"phase": 5, "question": "Does it hurt more when you move or cough?", "category": "Peritoneal Signs", "info_value": 0.18},
            {"phase": 5, "question": "Does it hurt when I press here and let go?", "category": "Rebound", "info_value": 0.20},
            {"phase": 6, "question": "When did you last eat?", "category": "Surgical Planning", "info_value": 0.08},
        ],
        "migraine": [
            {"phase": 1, "question": "What brings you in today?", "category": "Chief Complaint", "info_value": 0.1},
            {"phase": 2, "question": "When did this headache start?", "category": "Onset", "info_value": 0.12},
            {"phase": 3, "question": "Where is the pain located?", "category": "Location", "info_value": 0.15},
            {"phase": 3, "question": "Is it throbbing or constant pressure?", "category": "Quality", "info_value": 0.18},
            {"phase": 4, "question": "Does light bother you?", "category": "Photophobia", "info_value": 0.15},
            {"phase": 4, "question": "Does sound bother you?", "category": "Phonophobia", "info_value": 0.12},
            {"phase": 4, "question": "Any nausea or vomiting?", "category": "Associated", "info_value": 0.12},
            {"phase": 5, "question": "Is this the worst headache of your life?", "category": "Red Flag - SAH", "info_value": 0.25},
            {"phase": 5, "question": "Any neck stiffness?", "category": "Red Flag - Meningitis", "info_value": 0.20},
            {"phase": 6, "question": "Have you had headaches like this before?", "category": "History", "info_value": 0.10},
        ],
    }

    # Clinical phase definitions
    CLINICAL_PHASES = {
        1: "Chief Complaint",
        2: "History of Present Illness - Onset/Timing",
        3: "History of Present Illness - Characterization",
        4: "Associated Symptoms",
        5: "Red Flags & Physical Exam",
        6: "Risk Factors & History"
    }

    def __init__(self):
        self.question_history = []
        self.relevancy_scores = []
        self.cumulative_info_gain = 0.0
        self.current_phase = 1

    def reset(self):
        """Reset analyzer state"""
        self.question_history = []
        self.relevancy_scores = []
        self.cumulative_info_gain = 0.0
        self.current_phase = 1

    def calculate_entropy(self, probabilities):
        """Calculate Shannon entropy of probability distribution"""
        entropy = 0.0
        for p in probabilities.values():
            if p > 0:
                entropy -= p * math.log2(p)
        return entropy

    def calculate_information_gain(self, prior_probs, posterior_probs):
        """
        Calculate information gain (entropy reduction) from a question.
        Higher values = more discriminating question.
        """
        prior_entropy = self.calculate_entropy(prior_probs)
        posterior_entropy = self.calculate_entropy(posterior_probs)
        info_gain = prior_entropy - posterior_entropy
        return max(0, info_gain)  # Ensure non-negative

    def classify_question_phase(self, question):
        """Determine which clinical phase a question belongs to"""
        q_lower = question.lower()

        # Phase 1: Chief Complaint
        if any(phrase in q_lower for phrase in ["brings you in", "help you with", "what's bothering", "what's wrong"]):
            return 1

        # Phase 2: Onset/Timing
        if any(phrase in q_lower for phrase in ["when did", "how long", "start", "begin", "first notice"]):
            return 2

        # Phase 3: Characterization (OPQRST)
        if any(phrase in q_lower for phrase in ["describe", "what does it feel", "sharp", "dull", "scale of",
                                                  "where exactly", "point to", "go anywhere", "radiat", "spread",
                                                  "better", "worse", "constant", "come and go"]):
            return 3

        # Phase 4: Associated Symptoms
        if any(phrase in q_lower for phrase in ["nausea", "vomit", "fever", "sweat", "dizzy", "short of breath",
                                                  "light bother", "sound bother", "appetite", "weakness", "numb"]):
            return 4

        # Phase 5: Red Flags & Physical Exam
        if any(phrase in q_lower for phrase in ["worst headache", "thunderclap", "sudden", "rash", "stiff neck",
                                                  "press", "let go", "rebound", "close your eye", "raise your",
                                                  "smile", "exam", "check"]):
            return 5

        # Phase 6: Risk Factors & History
        if any(phrase in q_lower for phrase in ["smoke", "diabetes", "blood pressure", "cholesterol", "family",
                                                  "history", "before", "medical problems", "medications", "allergies"]):
            return 6

        return 3  # Default to characterization phase

    def find_similar_expert_question(self, user_question, case_id):
        """Find the most similar expert question and calculate alignment score"""
        expert_sequence = self.EXAMPLE_EXPERT_SEQUENCES.get(case_id, [])
        if not expert_sequence:
            return None, 0.0

        user_words = set(user_question.lower().split())
        best_match = None
        best_score = 0.0

        for expert_q in expert_sequence:
            expert_words = set(expert_q['question'].lower().split())
            # Jaccard similarity
            intersection = len(user_words.intersection(expert_words))
            union = len(user_words.union(expert_words))
            similarity = intersection / union if union > 0 else 0

            if similarity > best_score:
                best_score = similarity
                best_match = expert_q

        return best_match, best_score

    def get_phase_appropriate_score(self, question_phase, current_question_number):
        """
        Score how appropriate the question phase is given the interview progress.
        Early questions should be phases 1-2, middle should be 3-4, late should be 5-6.
        """
        expected_phase = min(6, 1 + (current_question_number // 2))
        phase_diff = abs(question_phase - expected_phase)

        if phase_diff == 0:
            return 1.0  # Perfect phase alignment
        elif phase_diff == 1:
            return 0.8  # Close enough
        elif phase_diff == 2:
            return 0.5  # Somewhat off
        else:
            return 0.3  # Wrong phase for this point in interview

    def analyze_question(self, question, prior_probs, posterior_probs, case_id):
        """
        Comprehensive analysis of a question's clinical relevancy.
        Returns detailed metrics and feedback.
        """
        # Calculate information gain
        info_gain = self.calculate_information_gain(prior_probs, posterior_probs)
        self.cumulative_info_gain += info_gain

        # Classify question phase
        question_phase = self.classify_question_phase(question)
        self.current_phase = max(self.current_phase, question_phase)

        # Calculate phase appropriateness
        question_number = len(self.question_history) + 1
        phase_score = self.get_phase_appropriate_score(question_phase, question_number)

        # Find similar expert question
        expert_match, alignment_score = self.find_similar_expert_question(question, case_id)

        # Calculate probability changes
        prob_changes = {}
        for diagnosis in prior_probs:
            change = posterior_probs.get(diagnosis, 0) - prior_probs.get(diagnosis, 0)
            prob_changes[diagnosis] = change

        # Find biggest mover
        biggest_increase = max(prob_changes.items(), key=lambda x: x[1])
        biggest_decrease = min(prob_changes.items(), key=lambda x: x[1])

        # Overall relevancy score (0-100)
        relevancy_score = (
            (info_gain * 30) +  # Info gain contribution (0-30 typically)
            (phase_score * 30) +  # Phase appropriateness (0-30)
            (alignment_score * 40)  # Expert alignment (0-40)
        )
        relevancy_score = min(100, max(0, relevancy_score))

        # Store in history
        analysis = {
            'question': question,
            'question_number': question_number,
            'info_gain': info_gain,
            'info_gain_bits': info_gain,
            'cumulative_info_gain': self.cumulative_info_gain,
            'question_phase': question_phase,
            'phase_name': self.CLINICAL_PHASES.get(question_phase, "Unknown"),
            'phase_score': phase_score,
            'expert_match': expert_match,
            'alignment_score': alignment_score,
            'relevancy_score': relevancy_score,
            'prob_changes': prob_changes,
            'biggest_increase': biggest_increase,
            'biggest_decrease': biggest_decrease,
            'prior_entropy': self.calculate_entropy(prior_probs),
            'posterior_entropy': self.calculate_entropy(posterior_probs),
        }

        self.question_history.append(analysis)
        self.relevancy_scores.append(relevancy_score)

        return analysis

    def get_next_expert_suggestion(self, case_id, asked_count):
        """Get what the example expert would ask next"""
        expert_sequence = self.EXAMPLE_EXPERT_SEQUENCES.get(case_id, [])
        if asked_count < len(expert_sequence):
            return expert_sequence[asked_count]
        return None

    def format_analysis_display(self, analysis, case_id):
        """Format analysis results for display"""
        text = "### 📊 Question Analysis\n\n"

        # Relevancy Score with visual bar
        score = analysis['relevancy_score']
        if score >= 70:
            grade = "🟢 Excellent"
            color = "green"
        elif score >= 50:
            grade = "🟡 Good"
            color = "yellow"
        elif score >= 30:
            grade = "🟠 Fair"
            color = "orange"
        else:
            grade = "🔴 Needs Improvement"
            color = "red"

        bar_filled = int(score / 5)
        bar_empty = 20 - bar_filled
        score_bar = "█" * bar_filled + "░" * bar_empty

        text += f"**Clinical Relevancy Score: {score:.0f}/100** {grade}\n"
        text += f"`{score_bar}`\n\n"

        # Information Gain
        text += "---\n### 🔬 Information Gain\n"
        info_gain = analysis['info_gain_bits']
        if info_gain > 0.3:
            ig_rating = "High - Significantly narrowed differential"
        elif info_gain > 0.1:
            ig_rating = "Moderate - Helped narrow differential"
        elif info_gain > 0:
            ig_rating = "Low - Minimal new information"
        else:
            ig_rating = "None - No change to differential"

        text += f"- **Entropy Reduction:** {info_gain:.3f} bits\n"
        text += f"- **Impact:** {ig_rating}\n"
        text += f"- **Cumulative Info Gain:** {analysis['cumulative_info_gain']:.3f} bits\n\n"

        # Probability Impact
        text += "### 📈 Differential Impact\n"
        biggest_up = analysis['biggest_increase']
        biggest_down = analysis['biggest_decrease']

        if biggest_up[1] > 0.01:
            text += f"- ⬆️ **{biggest_up[0]}**: +{biggest_up[1]*100:.1f}%\n"
        if biggest_down[1] < -0.01:
            text += f"- ⬇️ **{biggest_down[0]}**: {biggest_down[1]*100:.1f}%\n"
        if abs(biggest_up[1]) <= 0.01 and abs(biggest_down[1]) <= 0.01:
            text += "- No significant probability changes\n"
        text += "\n"

        # Phase Analysis
        text += "### 🎯 Interview Phase\n"
        text += f"- **Your Question Phase:** {analysis['phase_name']} (Phase {analysis['question_phase']})\n"
        text += f"- **Phase Timing Score:** {analysis['phase_score']*100:.0f}%\n\n"

        # Expert Comparison (with disclaimer)
        text += "---\n### 🤖 Example Expert Comparison\n"
        text += "⚠️ *Note: This is LLM-generated example data, NOT validated expert patterns*\n\n"

        if analysis['expert_match']:
            expert_q = analysis['expert_match']
            text += f"**Similar Expert Question:**\n"
            text += f"> \"{expert_q['question']}\"\n"
            text += f"- Category: {expert_q['category']}\n"
            text += f"- Alignment Score: {analysis['alignment_score']*100:.0f}%\n\n"

        # What expert would ask next
        next_expert = self.get_next_expert_suggestion(case_id, len(self.question_history))
        if next_expert:
            text += f"**Example Expert's Next Question:**\n"
            text += f"> \"{next_expert['question']}\"\n"
            text += f"- Category: {next_expert['category']}\n"

        return text

    def get_session_summary(self):
        """Get summary of the entire interview session"""
        if not self.question_history:
            return "*No questions asked yet*"

        avg_score = sum(self.relevancy_scores) / len(self.relevancy_scores)
        total_questions = len(self.question_history)

        text = "### 📋 Session Summary\n\n"
        text += f"- **Questions Asked:** {total_questions}\n"
        text += f"- **Average Relevancy:** {avg_score:.0f}/100\n"
        text += f"- **Total Information Gain:** {self.cumulative_info_gain:.3f} bits\n"

        # Phase coverage
        phases_covered = set(q['question_phase'] for q in self.question_history)
        text += f"- **Phases Covered:** {len(phases_covered)}/6\n"

        return text


# Initialize relevancy analyzer
relevancy_analyzer = ClinicalRelevancyAnalyzer()
print("✅ Clinical relevancy analyzer initialized")

# --- Case Management ---
class CaseManager:
    """Manages case loading and switching"""

    def __init__(self):
        self.current_case = None
        self.cache = None
        self.case_data = None
        self.patient_context = ""

    def load_case(self, case_id):
        """Load a case and prime the cache"""
        if case_id not in CASES:
            return False, f"Case {case_id} not found"

        case_info = CASES[case_id]
        csv_path = case_info['csv_path']

        if not os.path.exists(csv_path):
            return False, f"Case file not found: {csv_path}"

        print(f"📂 Loading case: {case_info['name']} from {csv_path}")

        # Load case data
        try:
            self.case_data = pd.read_csv(csv_path)
            print(f"   Loaded {len(self.case_data)} Q&A pairs")
        except Exception as e:
            return False, f"Error loading case: {e}"

        # Create new semantic cache for this case
        cache_name = f"osce-{case_id}"
        self.cache = SemanticCache(
            name=cache_name,
            vectorizer=vectorizer,
            redis_client=redis_client,
            distance_threshold=0.2
        )

        # Prime the cache
        print("🧠 Priming cache...")
        start = time.time()
        for _, row in self.case_data.iterrows():
            if pd.notna(row['doctor_action']) and pd.notna(row['patient_response']):
                self.cache.store(row['doctor_action'], row['patient_response'])

        print(f"✅ Cache primed in {time.time()-start:.2f} seconds")

        # Build patient context for LLM fallback
        self.patient_context = self._build_context(case_info)
        self.current_case = case_id

        return True, f"Loaded {case_info['name']}"

    def _build_context(self, case_info):
        """Build context for LLM fallback"""
        context = f"""
You are a patient in a clinical exam.
Case: {case_info['name']}
Demographics: {case_info['patient_demographics']}
Chief Complaint: {case_info['chief_complaint']}
True Diagnosis: {case_info['true_diagnosis']} (don't reveal this directly)

Based on the case data, respond as this patient would. Keep responses:
- At a 4th grade reading level
- Conversational and natural
- Consistent with the diagnosis
- Including relevant positive and negative findings

Case findings from the data:
"""
        if self.case_data is not None:
            for _, row in self.case_data.head(20).iterrows():
                context += f"- Q: {row['doctor_action']} -> A: {row['patient_response']}\n"

        return context

    def get_response(self, question):
        """Get patient response for a question"""
        if self.cache is None:
            return "No case loaded", 0

        start = time.time()
        results = self.cache.check(question, num_results=1)
        latency = (time.time() - start) * 1000

        if results:
            return results[0]['response'], latency

        # LLM Fallback
        if llm_client:
            try:
                start = time.time()
                response = llm_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": self.patient_context},
                        {"role": "user", "content": question}
                    ],
                    temperature=0.7,
                    max_tokens=150
                )
                llm_latency = (time.time() - start) * 1000
                return response.choices[0].message.content, llm_latency
            except Exception as e:
                return f"(Error: {e})", 0

        return "(No response available)", 0

# Initialize case manager
case_manager = CaseManager()

# --- Session State ---
class SessionState:
    """Tracks session state including differential probabilities"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.differential_probs = {}
        self.elicited_findings = []
        self.asked_questions = []  # Track actual questions asked
        self.question_count = 0
        self.case_id = None
        self.last_analysis = None  # Store last question analysis
        self.findings_per_diagnosis = {}  # Track findings with sens/spec per diagnosis for plotting
        self.ordered_labs = {}  # Track ordered labs and their results
        self.lab_results_text = ""  # Formatted lab results for display
        relevancy_analyzer.reset()  # Reset the relevancy analyzer too

    def initialize_differentials(self, case_id):
        """Initialize differential probabilities for a case"""
        if case_id not in CASES:
            return

        self.case_id = case_id
        differentials = CASES[case_id]['initial_differentials']
        # Start with equal probabilities
        n = len(differentials)
        self.differential_probs = {d: 1.0/n for d in differentials}
        # Initialize findings tracking for each diagnosis
        self.findings_per_diagnosis = {d: [] for d in differentials}

    def update_differential(self, question, response):
        """Update differentials based on Q&A and analyze clinical relevancy"""
        # Store prior probabilities for analysis
        prior_probs = self.differential_probs.copy()

        # Extract findings
        findings = diff_engine.extract_findings_from_text(question, response)

        for finding, present in findings:
            if finding not in self.elicited_findings:
                self.elicited_findings.append(finding)
                self.differential_probs = diff_engine.update_probabilities(
                    self.differential_probs, finding, present
                )

                # Track sensitivity/specificity data for each diagnosis
                finding_lower = finding.lower()
                for diagnosis in self.findings_per_diagnosis.keys():
                    # Get sens/spec from CASE_FINDINGS
                    if finding_lower in diff_engine.CASE_FINDINGS:
                        finding_data = diff_engine.CASE_FINDINGS[finding_lower]
                        if diagnosis in finding_data:
                            sens, spec = finding_data[diagnosis]
                            self.findings_per_diagnosis[diagnosis].append({
                                'finding': finding,
                                'sensitivity': sens,
                                'specificity': spec,
                                'status': 'present' if present else 'absent'
                            })

        self.question_count += 1

        # Analyze the question's clinical relevancy
        self.last_analysis = relevancy_analyzer.analyze_question(
            question,
            prior_probs,
            self.differential_probs,
            self.case_id
        )

    def get_differential_display(self):
        """Format differential for display"""
        if not self.differential_probs:
            return "*Select a case to begin*"

        # Sort by probability
        sorted_diffs = sorted(
            self.differential_probs.items(),
            key=lambda x: x[1],
            reverse=True
        )

        text = "### Current Differential Diagnosis\n\n"

        for i, (diagnosis, prob) in enumerate(sorted_diffs, 1):
            # Color code by probability
            if prob > 0.4:
                emoji = "🔴"
            elif prob > 0.2:
                emoji = "🟡"
            else:
                emoji = "⚪"

            bar_length = int(prob * 20)
            bar = "█" * bar_length + "░" * (20 - bar_length)

            text += f"{i}. {emoji} **{diagnosis}**\n"
            text += f"   `{bar}` {prob*100:.1f}%\n\n"

        if self.elicited_findings:
            text += "\n---\n### Findings Elicited\n"
            for finding in self.elicited_findings[-5:]:  # Last 5
                text += f"- {finding}\n"

        return text

    def get_sens_spec_plot(self, diagnosis):
        """Generate sensitivity/specificity plot for a diagnosis"""
        if diagnosis not in self.differential_probs:
            return None

        findings_data = self.findings_per_diagnosis.get(diagnosis, [])
        current_prob = self.differential_probs.get(diagnosis, 0.5)

        return generate_sens_spec_plot(diagnosis, findings_data, current_prob)

    def get_all_diagnoses(self):
        """Get list of all diagnoses for dropdown"""
        if not self.differential_probs:
            return []
        return list(self.differential_probs.keys())

    def get_available_labs(self):
        """Get list of available labs - all labs are available for all cases"""
        return list(UNIVERSAL_LABS.keys())

    def order_lab(self, lab_code):
        """Order a lab test and get results, updating differential diagnosis"""
        if not self.case_id:
            return None, "No case selected"

        if lab_code not in UNIVERSAL_LABS:
            return None, f"Lab '{lab_code}' not available"

        if lab_code in self.ordered_labs:
            return self.ordered_labs[lab_code], "Already ordered"

        # Get lab info from UNIVERSAL_LABS
        lab_meta = UNIVERSAL_LABS[lab_code]

        # Get case-specific results from LAB_RESULTS
        case_results = LAB_RESULTS.get(self.case_id, {})
        lab_result_data = case_results.get(lab_code, {
            "result": "Results pending...",
            "interpretation": "No specific results available for this case",
            "finding": "normal"
        })

        # Build lab_info object combining universal info with case-specific results
        lab_info = {
            'name': lab_meta['name'],
            'category': lab_meta['category'],
            'turnaround': lab_meta['turnaround'],
            'result': lab_result_data['result'],
            'interpretation': lab_result_data['interpretation'],
            'finding': lab_result_data['finding']
        }

        self.ordered_labs[lab_code] = lab_info

        # Update differential based on lab finding using LAB_FINDINGS_SENS_SPEC
        finding_name = lab_result_data['finding']
        if finding_name in LAB_FINDINGS_SENS_SPEC:
            finding_label = f"Lab: {finding_name}"
            if finding_label not in self.elicited_findings:
                self.elicited_findings.append(finding_label)

                sens_spec_data = LAB_FINDINGS_SENS_SPEC[finding_name]

                # Update probabilities using Bayesian inference
                updated_probs = {}
                for diagnosis, prior in self.differential_probs.items():
                    if diagnosis in sens_spec_data:
                        sens, spec = sens_spec_data[diagnosis]
                        # Finding is present (lab result is positive/abnormal as defined)
                        lr = sens / (1 - spec) if spec < 1 else 10.0
                        prior_odds = prior / (1 - prior) if prior < 1 else 100
                        posterior_odds = prior_odds * lr
                        updated_probs[diagnosis] = posterior_odds / (1 + posterior_odds)
                    else:
                        updated_probs[diagnosis] = prior

                # Normalize
                total = sum(updated_probs.values())
                if total > 0:
                    self.differential_probs = {k: v/total for k, v in updated_probs.items()}

                # Track for plotting
                for diagnosis in self.findings_per_diagnosis.keys():
                    if diagnosis in sens_spec_data:
                        sens, spec = sens_spec_data[diagnosis]
                        self.findings_per_diagnosis[diagnosis].append({
                            'finding': finding_label,
                            'sensitivity': sens,
                            'specificity': spec,
                            'status': 'present'
                        })

        # Update lab results display text
        self._update_lab_results_text()

        return lab_info, "Success"

    def _update_lab_results_text(self):
        """Update the formatted lab results text"""
        if not self.ordered_labs:
            self.lab_results_text = "*No labs ordered yet*"
            return

        text = "### Lab Results\n\n"
        for lab_code, lab_info in self.ordered_labs.items():
            text += f"**{lab_info['name']}** ({lab_info['turnaround']})\n"
            text += f"- Result: {lab_info['result']}\n"
            text += f"- *{lab_info['interpretation']}*\n\n"

        self.lab_results_text = text

    def get_lab_results_display(self):
        """Get formatted lab results for display"""
        if not self.ordered_labs:
            return "*No labs ordered yet. Select a lab from the dropdown above.*"
        return self.lab_results_text

session = SessionState()

# --- UI Response Function ---
def respond(message, history, case_id):
    """Main response function"""
    if not message:
        return history, session.get_differential_display(), "", "", []

    if case_manager.current_case != case_id:
        success, msg = case_manager.load_case(case_id)
        if not success:
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": f"Error: {msg}"})
            return history, session.get_differential_display(), "", "", []
        session.reset()
        session.initialize_differentials(case_id)

    # Get patient response
    response, latency = case_manager.get_response(message)

    # Track the question asked
    session.asked_questions.append(message)

    # Update differential (this also runs the relevancy analysis)
    session.update_differential(message, response)

    # Format response with latency
    if latency > 0:
        response_text = f"{response}\n\n*({latency:.1f}ms)*"
    else:
        response_text = response

    # Update history
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response_text})

    # Get clinical suggestions - prioritized by info gain and phase
    suggestions = diff_engine.get_suggested_questions(
        session.differential_probs,
        session.asked_questions,
        case_id=case_id,
        question_count=session.question_count
    )
    suggestion_texts = [s['question'] for s in suggestions]

    # Generate clinical notes
    case_info = CASES.get(case_id, {})
    notes = f"""**Case: {case_info.get('name', 'Unknown')}**
**Category:** {case_info.get('category', 'Unknown')}
**Questions Asked:** {session.question_count}

---
**Suggested Next Questions:**
"""
    for s in suggestions[:3]:
        notes += f"- {s['question']}\n  *{s['rationale']}*\n"

    # Get analysis display
    analysis_text = ""
    if session.last_analysis:
        analysis_text = relevancy_analyzer.format_analysis_display(session.last_analysis, case_id)

    return history, session.get_differential_display(), notes, analysis_text, suggestion_texts

def change_case(case_id):
    """Handle case change"""
    session.reset()
    session.initialize_differentials(case_id)
    case_manager.load_case(case_id)

    case_info = CASES.get(case_id, {})
    welcome = f"""**Case Loaded: {case_info.get('name', 'Unknown')}**

**Patient:** {case_info.get('patient_demographics', 'Unknown')}
**Chief Complaint:** {case_info.get('chief_complaint', 'Unknown')}

Begin the interview by asking an open-ended question like "What brings you in today?"
"""
    # Get initial suggestions for this case (question_count=0 for opening questions)
    suggestions = diff_engine.get_suggested_questions(
        session.differential_probs,
        [],  # No questions asked yet
        case_id=case_id,
        question_count=0
    )
    suggestion_texts = [s['question'] for s in suggestions]

    # Initial analysis display with expert suggestion
    initial_analysis = """### 📊 Question Analysis

*Ask your first question to see clinical relevancy analysis*

---
### 🤖 Example Expert Comparison
⚠️ *Note: This is LLM-generated example data, NOT validated expert patterns*

**Example Expert's First Question:**
> "What brings you in today?"
- Category: Chief Complaint
- This opens the interview and lets the patient tell their story
"""

    return [], session.get_differential_display(), welcome, initial_analysis, suggestion_texts

# --- UI Setup ---
with gr.Blocks(title="Comprehensive OSCE Training", theme=gr.themes.Soft()) as demo:
    # Compact header with info accordion
    with gr.Row():
        gr.Markdown("# 🏥 OSCE Training System")
        with gr.Accordion("ℹ️ About", open=False):
            gr.Markdown("""
            Practice clinical interviews with multiple patient cases and real-time differential diagnosis feedback.

            **Features:**
            - 📋 **Multiple Cases** - Bell's Palsy, Chest Pain, Appendicitis, Migraine
            - 🔬 **Differential Diagnosis Engine** - Watch probabilities update in real-time
            - 🧪 **Order Labs & Imaging** - Order tests and see how results affect the differential
            - 📊 **Sensitivity/Specificity Plots** - Visualize diagnostic test characteristics
            - 📈 **Information Gain Metrics** - Quantitative feedback on question effectiveness
            """)

    with gr.Row():
        case_selector = gr.Dropdown(
            choices=[(CASES[k]['name'], k) for k in CASES.keys()],
            value="bells_palsy",
            label="Select Patient Case",
            interactive=True,
            scale=1
        )

    # Patient info display (chief complaint + vitals)
    patient_info_display = gr.Markdown("*Select a case to see patient information*")

    with gr.Row():
        # Left column - Chat interface
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(
                label="Patient Interview",
                height=400,
                show_label=True,
                type="messages"
            )

            # Suggestions area
            gr.Markdown("### 💡 Suggested Questions")
            with gr.Row():
                sug_btn_1 = gr.Button("", visible=False, size="sm")
                sug_btn_2 = gr.Button("", visible=False, size="sm")
                sug_btn_3 = gr.Button("", visible=False, size="sm")
            with gr.Row():
                sug_btn_4 = gr.Button("", visible=False, size="sm")
                sug_btn_5 = gr.Button("", visible=False, size="sm")
                sug_btn_6 = gr.Button("", visible=False, size="sm")

            msg = gr.Textbox(
                label="Your Question",
                placeholder="Ask the patient a question...",
                show_label=True
            )
            with gr.Row():
                submit = gr.Button("Send", variant="primary")
                clear = gr.Button("Clear & Reset")

        # Right column - Differential and Clinical Notes
        with gr.Column(scale=1):
            differential_display = gr.Markdown("*Select a case to begin*")

            gr.Markdown("---")

            # Sensitivity/Specificity Plot Section
            gr.Markdown("### 📊 Sensitivity/Specificity Analysis")
            gr.Markdown("*Select a diagnosis to view its sens/spec plot*")
            diagnosis_selector = gr.Dropdown(
                choices=[],
                label="Select Diagnosis",
                interactive=True
            )
            sens_spec_plot = gr.Image(
                label="Sensitivity vs Specificity Plot",
                height=350,
                show_label=False
            )

            gr.Markdown("---")

            # Lab Ordering Section
            gr.Markdown("### 🧪 Order Labs / Imaging")
            # Build initial lab choices
            initial_lab_choices = []
            categories = {}
            for lab_code, lab_info in UNIVERSAL_LABS.items():
                cat = lab_info['category']
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append((lab_code, lab_info))
            for cat in sorted(categories.keys()):
                for lab_code, lab_info in categories[cat]:
                    display_name = f"[{cat}] {lab_info['name']} ({lab_info['turnaround']})"
                    initial_lab_choices.append((display_name, lab_code))

            with gr.Row():
                lab_selector = gr.Dropdown(
                    choices=initial_lab_choices,
                    label="Select Lab/Imaging",
                    interactive=True,
                    scale=3
                )
                order_lab_btn = gr.Button("Order", variant="primary", scale=1)

            lab_results_display = gr.Markdown("*No labs ordered yet. Select a lab from the dropdown above.*")

            gr.Markdown("---")

            # Clinical notes
            gr.Markdown("### 📝 Clinical Notes")
            clinical_notes = gr.Markdown("")

    # State for suggestions
    suggestions_state = gr.State([])

    def get_patient_info_display(case_id):
        """Format patient info (demographics, chief complaint, vitals) for display"""
        if case_id not in CASES:
            return "*Select a case to see patient information*"
        case = CASES[case_id]
        vitals = case.get('vitals', {})
        vitals_str = " | ".join([f"**{k}:** {v}" for k, v in vitals.items()])
        return f"""**Patient:** {case['patient_demographics']} | **Chief Complaint:** {case['chief_complaint']}

**Vitals:** {vitals_str}"""

    def update_suggestion_buttons(suggestions):
        updates = []
        for i in range(6):
            if i < len(suggestions):
                updates.append(gr.update(value=suggestions[i], visible=True))
            else:
                updates.append(gr.update(value="", visible=False))
        return updates

    def fill_textbox(text):
        # Extract the actual question from "Ask about: X" format
        if text.startswith("Ask about: "):
            return f"Do you have {text[11:].lower()}?"
        return text

    def generate_plot_for_diagnosis(diagnosis):
        """Generate sensitivity/specificity plot when diagnosis is selected"""
        if not diagnosis:
            return None
        return session.get_sens_spec_plot(diagnosis)

    def get_lab_choices_for_case(case_id):
        """Get lab choices with full names for dropdown - all labs available for all cases"""
        # Group labs by category for better organization
        choices = []
        categories = {}
        for lab_code, lab_info in UNIVERSAL_LABS.items():
            cat = lab_info['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append((lab_code, lab_info))

        # Build choices sorted by category
        for cat in sorted(categories.keys()):
            for lab_code, lab_info in categories[cat]:
                display_name = f"[{cat}] {lab_info['name']} ({lab_info['turnaround']})"
                choices.append((display_name, lab_code))

        return choices

    def order_lab_handler(lab_code):
        """Handle lab ordering"""
        if not lab_code:
            return (
                session.get_differential_display(),
                session.get_lab_results_display(),
                session.get_sens_spec_plot(session.get_all_diagnoses()[0]) if session.get_all_diagnoses() else None
            )

        lab_info, status = session.order_lab(lab_code)

        # Return updated differential, lab results, and plot
        diagnoses = session.get_all_diagnoses()
        current_plot = session.get_sens_spec_plot(diagnoses[0]) if diagnoses else None

        return (
            session.get_differential_display(),
            session.get_lab_results_display(),
            current_plot
        )

    def respond_and_update(message, history, case_id):
        new_history, diff_display, notes, analysis, suggestions = respond(message, history, case_id)
        button_updates = update_suggestion_buttons(suggestions)
        # Get updated diagnosis list for dropdown
        diagnoses = session.get_all_diagnoses()
        diagnosis_dropdown_update = gr.update(choices=diagnoses, value=diagnoses[0] if diagnoses else None)
        # Generate initial plot for first diagnosis
        initial_plot = session.get_sens_spec_plot(diagnoses[0]) if diagnoses else None
        # Get lab results display
        lab_results = session.get_lab_results_display()
        return [new_history, diff_display, notes] + button_updates + ["", suggestions, diagnosis_dropdown_update, initial_plot, lab_results]

    def case_change_handler(case_id):
        history, diff_display, notes, analysis, suggestions = change_case(case_id)
        button_updates = update_suggestion_buttons(suggestions)
        # Get diagnosis list for dropdown
        diagnoses = session.get_all_diagnoses()
        diagnosis_dropdown_update = gr.update(choices=diagnoses, value=diagnoses[0] if diagnoses else None)
        # Generate initial plot for first diagnosis
        initial_plot = session.get_sens_spec_plot(diagnoses[0]) if diagnoses else None
        # Get available labs for this case
        lab_choices = get_lab_choices_for_case(case_id)
        lab_dropdown_update = gr.update(choices=lab_choices, value=None)
        # Reset lab results display
        lab_results = session.get_lab_results_display()
        # Get patient info display
        patient_info = get_patient_info_display(case_id)
        return [patient_info, history, diff_display, notes] + button_updates + [suggestions, diagnosis_dropdown_update, initial_plot, lab_dropdown_update, lab_results]

    # Event handlers - includes diagnosis dropdown, plot, and lab ordering
    outputs = [chatbot, differential_display, clinical_notes,
               sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6,
               msg, suggestions_state, diagnosis_selector, sens_spec_plot, lab_results_display]

    msg.submit(respond_and_update, [msg, chatbot, case_selector], outputs)
    submit.click(respond_and_update, [msg, chatbot, case_selector], outputs)

    case_outputs = [patient_info_display, chatbot, differential_display, clinical_notes,
                    sug_btn_1, sug_btn_2, sug_btn_3, sug_btn_4, sug_btn_5, sug_btn_6,
                    suggestions_state, diagnosis_selector, sens_spec_plot, lab_selector, lab_results_display]
    case_selector.change(case_change_handler, [case_selector], case_outputs)

    # Diagnosis selector handler - generates plot when diagnosis is selected
    diagnosis_selector.change(generate_plot_for_diagnosis, [diagnosis_selector], [sens_spec_plot])

    # Lab ordering handler
    order_lab_btn.click(
        order_lab_handler,
        [lab_selector],
        [differential_display, lab_results_display, sens_spec_plot]
    )

    # Suggestion button handlers
    sug_btn_1.click(fill_textbox, [sug_btn_1], [msg])
    sug_btn_2.click(fill_textbox, [sug_btn_2], [msg])
    sug_btn_3.click(fill_textbox, [sug_btn_3], [msg])
    sug_btn_4.click(fill_textbox, [sug_btn_4], [msg])
    sug_btn_5.click(fill_textbox, [sug_btn_5], [msg])
    sug_btn_6.click(fill_textbox, [sug_btn_6], [msg])

    def reset_all(case_id):
        return case_change_handler(case_id)

    clear.click(reset_all, [case_selector], case_outputs)

    # Initialize suggestions on page load
    def initialize_on_load():
        """Initialize the UI with default case and suggestions"""
        return case_change_handler("bells_palsy")

    demo.load(initialize_on_load, outputs=case_outputs)

if __name__ == "__main__":
    # Load default case
    case_manager.load_case("bells_palsy")
    session.initialize_differentials("bells_palsy")

    print("🌟 Launching Comprehensive OSCE Training...")
    demo.launch(server_name="127.0.0.1", server_port=7890, share=False)
