from flask import Flask, render_template, request, jsonify

import os

import google.generativeai as genai

from datetime import datetime

app = Flask(__name__)

# Sample Medical Records Database

sample_clinical_cases = [

  {

    "case_id": "C001",

    "age": 45,

    "gender": "Female",

    "symptoms": ["persistent cough", "low-grade fever", "fatigue"],

    "medical_history": ["asthma", "seasonal allergies"],

    "diagnosis": "COVID-19",

    "treatment": "Antiviral medication, rest, monitoring",

    "outcome": "Full recovery after 3 weeks",

    "complications": None

  },

  {

    "case_id": "C002",

    "age": 16,

    "gender": "Male",

    "symptoms": ["severe abdominal pain", "nausea", "fever"],

    "medical_history": ["none"],

    "diagnosis": "Acute appendicitis",

    "treatment": "Laparoscopic appendectomy",

    "outcome": "Successful recovery",

    "complications": "None"

  }

]

sample_medical_literature = [

  {

    "paper_id": "ML001",

    "title": "Novel Treatment Approaches for Metformin-Resistant Type 2 Diabetes",

    "authors": "Johnson et al.",

    "publication_date": "2023",

    "journal": "Diabetes Care",

    "key_findings": [

      "GLP-1 receptor agonists showed 67% success rate",

      "SGLT2 inhibitors reduced HbA1c by 1.2%",

      "Combination therapy more effective than monotherapy"

    ],

    "methodology": "Randomized controlled trial",

    "sample_size": 500

  },

  {

    "paper_id": "ML002",

    "title": "Immunotherapy Outcomes in Advanced Melanoma",

    "authors": "Smith et al.",

    "publication_date": "2024",

    "journal": "Cancer Research",

    "key_findings": [

      "PD-1 inhibitors showed 45% response rate",

      "Combination therapy improved survival by 40%",

      "Early intervention critical for success"

    ],

    "methodology": "Multi-center clinical trial",

    "sample_size": 300

  }

]

sample_symptom_cases = [

  {

    "symptom_id": "S001",

    "presenting_symptoms": ["chest pain", "shortness of breath", "dizziness"],

    "diagnosis": "Pulmonary Embolism",

    "risk_factors": ["recent surgery", "prolonged immobility"],

    "recommended_specialists": ["Pulmonologist", "Hematologist"],

    "urgency_level": "High",

    "diagnostic_tests": ["D-dimer", "CT pulmonary angiogram"]

  },

  {

    "symptom_id": "S002",

    "presenting_symptoms": ["high fever", "rash", "fatigue"],

    "diagnosis": "Measles",

    "risk_factors": ["unvaccinated", "exposure to infected individual"],

    "recommended_specialists": ["Pediatrician", "Infectious Disease Specialist"],

    "urgency_level": "Medium",

    "diagnostic_tests": ["Antibody test", "Viral culture"]

  }

]

sample_drug_interactions = [

  {

    "interaction_id": "D001",

    "medications": ["Lisinopril", "Metformin", "Ibuprofen"],

    "severity": "Moderate",

    "effects": [

      "Reduced blood pressure control",

      "Increased risk of kidney dysfunction"

    ],

    "recommendations": [

      "Monitor blood pressure closely",

      "Consider alternative pain medication",

      "Regular kidney function testing"

    ],

    "alternatives": ["Acetaminophen for pain relief"]

  },

  {

    "interaction_id": "D002",

    "medications": ["Sertraline", "Omeprazole", "Diphenhydramine"],

    "severity": "Mild to Moderate",

    "effects": [

      "Increased sedation",

      "Potential serotonin syndrome risk"

    ],

    "recommendations": [

      "Avoid concurrent use of multiple sedating medications",

      "Consider alternative sleep aids",

      "Monitor for excessive drowsiness"

    ],

    "alternatives": ["Melatonin for sleep", "Alternative SSRI"]

  }

]

from flask import Flask, render_template, request, jsonify

import os

import google.generativeai as genai

import markdown2

def format_markdown_response(text):

  """Format the response with proper markdown and styling"""

  # Convert markdown to HTML with extras

  html = markdown2.markdown(text, extras=['fenced-code-blocks', 'tables', 'break-on-newline'])

  # Enhance emoji display

  emoji_map = {

    '🏥': '<span class="emoji hospital">🏥</span>',

    '💊': '<span class="emoji medication">💊</span>',

    '⚠️': '<span class="emoji warning">⚠️</span>',

    '📊': '<span class="emoji stats">📊</span>',

    '📋': '<span class="emoji clipboard">📋</span>',

    '👨‍⚕️': '<span class="emoji doctor">👨‍⚕️</span>',

    '🔬': '<span class="emoji research">🔬</span>',

    '📚': '<span class="emoji book">📚</span>',

    '🔍': '<span class="emoji search">🔍</span>',

    '🚨': '<span class="emoji alert">🚨</span>',

  }

  for emoji, styled_emoji in emoji_map.items():

    html = html.replace(emoji, styled_emoji)

  return html

def get_ai_response(query_type, user_query):

  # Enhanced prompts with markdown formatting

  base_context = {

    'clinical': f"""As a medical AI assistant, analyze this case using our database and current query:

          Historical Cases: {sample_clinical_cases}

          Current Query: {user_query}

          # Clinical Analysis Report

          ## 🏥 Similar Case Analysis

          [Analyze similar cases from database, highlighting key matches]

          ## 💊 Treatment Recommendations

          [Provide evidence-based treatment options]

          ## ⚠️ Potential Complications

          [List possible complications and risk factors]

          ## 📊 Success Rates

          [Provide statistical analysis based on similar cases]

          ## 📋 Follow-up Plan

          [Detailed follow-up recommendations]""",

    'literature': f"""As a medical research assistant, analyze based on our database and query:

           Research Database: {sample_medical_literature}

           Current Query: {user_query}

           # Literature Review Report

           ## 📚 Relevant Studies

           [List and analyze relevant studies]

           ## 🔬 Key Findings

           [Summarize major research findings]

           ## 📈 Treatment Efficacy

           [Analyze treatment effectiveness]

           ## 📊 Statistical Evidence

           [Present key statistics]

           ## 🔮 Future Research Directions

           [Recommend future research areas]""",

    'symptom': f"""As a medical diagnosis assistant, analyze these symptoms using our database:

          Symptom Database: {sample_symptom_cases}

          Current Symptoms: {user_query}

          # Symptom Analysis Report

          ## 🔍 Potential Diagnoses

          [List and analyze possible diagnoses]

          ## ⚠️ Risk Factors

          [Identify key risk factors]

          ## 👨‍⚕️ Specialist Recommendations

          [Recommend appropriate specialists]

          ## 🚨 Urgency Assessment

          [Assess urgency level]

          ## 📋 Next Steps

          [Provide action plan]""",

    'drug': f"""As a pharmaceutical expert, analyze these medications using our interaction database:

         Drug Database: {sample_drug_interactions}

         Current Query: {user_query}

         # Drug Interaction Analysis Report

         ## ⚠️ Interaction Risks

         [Analyze potential interactions]

         ## 📊 Risk Levels

         [Assess risk severity]

         ## 💊 Alternative Medications

         [Suggest alternatives]

         ## 📋 Monitoring Requirements

         [List required monitoring]

         ## ⚕️ Safety Precautions

         [Provide safety guidelines]"""

  }

  try:

    os.environ["GEMINI_API_KEY"] = "AIzaSyDLeTjP_ENbbHRTg8nSRoyp8RxmZCM2wes"

    genai.configure(api_key=os.environ["GEMINI_API_KEY"])

    generation_config = {

      "temperature": 0.9,

      "top_p": 0.95,

      "top_k": 64,

      "max_output_tokens": 8192,

    }

    model = genai.GenerativeModel(

      model_name="gemini-1.5-flash",

      generation_config=generation_config,

    )

    prompt = base_context[query_type]

    response = model.generate_content(prompt)

    # Format response with markdown and styling

    formatted_response = format_markdown_response(response.text)

    return {

      "status": "success",

      "response": formatted_response,

      "raw_response": response.text

    }

  except Exception as e:

    return {"status": "error", "response": f"Error: {str(e)}"}

@app.route('/')

def home():

  return render_template('index.html')

@app.route('/query', methods=['POST'])

def process_query():

  data = request.json

  query_type = data.get('type')

  user_query = data.get('query')

  response = get_ai_response(query_type, user_query)

  return jsonify(response)

if __name__ == '__main__':

  app.run(debug=True)

