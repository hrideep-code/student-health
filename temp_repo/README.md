# SMARTVITALS – Student Health Analytics Dashboard

A data-driven dashboard designed to analyse student health records, visualise health trends, and provide meaningful insights through interactive analytics and an AI-powered health assistant.

---

## About the Project

**SMARTVITALS** is a web-based Student Health Analytics Dashboard developed using Python and Streamlit.

The application brings together student health records from multiple schools and presents them through interactive charts, statistical summaries, filters, and an AI-powered assistant.

The primary goal is to make student health data easier to understand, monitor, and analyse, helping users identify patterns and trends in school health records.

## Features

### 1. Overview Dashboard
- Summary statistics and key health indicators.
- School-wise and year-wise data visualisation.
- Monthly check-up trends.
- Gender-wise and class-wise analysis.
- Interactive filters for exploring records.
- Editable student health records.

### 2. Eyesight Analysis
- Analysis of right-eye and left-eye vision.
- Comparison of eyesight measurements.
- Eyesight distribution visualisations.
- Colour vision analysis.

### 3. Other Health Indicators
- Blood group distribution.
- Family doctor availability.
- Hygiene-related analysis.
- BMI and weight-status analysis.
- Other available student health indicators.

### 4. AI Health Assistant
- AI-powered conversational interface.
- Answers questions about aggregated student health data.
- Provides general health-related information.
- Supports natural-language interaction.
- Uses dataset-based insights to answer analytical questions.

### 5. Data Management
- Supports multiple Excel datasets.
- Combines records from different schools.
- Allows users to edit records through an interactive data table.
- Saves supported edits back to their respective Excel workbooks.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Pandas | Data processing and manipulation |
| Plotly | Interactive charts and visualisations |
| OpenPyXL | Excel file reading and writing |
| Google Gemini API | AI-powered health assistant |
| Supabase | Backend service / integration, where configured |

---

## Project Structure

```text
SMARTVITALS/
│
├── app.py
├── data_util.py
├── requirements.txt
│
├── data/
│   ├── school_dataset_1.xlsx
│   └── school_dataset_2.xlsx
│
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Eyesight_Analysis.py
│   ├── 3_Other_Health_Indicators.py
│   └── 4_AI_Health_Assist.py
│
├── components/
│   ├── header.py
│   ├── metric_cards.py
│   └── charts.py
│
├── styles/
│   └── theme.py
│
└── assets/
    └── smartvitals_icon.png
```

*Note: Update this structure if your project folders or filenames change.*

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd SMARTVITALS
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Keys

Create a `.streamlit/secrets.toml` file:

```toml
GEMINI_API_KEY = "your_gemini_api_key"
```

Add any other credentials required by your configured integrations.

**Important:** Never upload API keys, credentials, or confidential student records to a public GitHub repository.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Dataset Information

SMARTVITALS supports Excel-based student health datasets.

The datasets may contain information relating to:

- Student demographics
- Date of birth and age
- Gender
- Class and school
- Height and weight
- Blood group
- Eyesight measurements
- Colour vision
- Hygiene
- Medical history
- Health check-up dates

Data is processed and standardised before being combined for analysis.

---

## AI Health Assistant

The AI Health Assistant integrates the Google Gemini API to support natural-language interaction.

It is designed to:
- Answer questions about available dataset statistics.
- Explain trends and distributions.
- Provide general health education.
- Make health information easier to understand.

The assistant is intended for informational and analytical purposes only. It does not replace professional medical advice or diagnosis.

---

## Deployment

The application can be deployed using **Streamlit Community Cloud**.

General deployment steps:

1. Push the project to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub repository.
4. Select `app.py` as the main application file.
5. Configure the required secrets.
6. Deploy the application.

**Deployment note:** Streamlit Community Cloud uses an ephemeral local filesystem. For persistent Excel edits in a deployed application, configure an external storage solution rather than relying solely on local workbook modifications.

---

## Privacy and Data Security

Student health records may contain sensitive personal information.

- Avoid committing identifiable student records to GitHub.
- Exclude confidential datasets from public deployments.
- Store API keys and credentials securely.
- Use anonymised or aggregated information wherever possible.
- Restrict access to the dashboard and its underlying data.

---

## Future Enhancements

- Improved data visualisation and reporting.
- More advanced health trend analysis.
- Enhanced AI-assisted analytics.
- Persistent cloud-based data storage.
- Exportable reports and summaries.
- Additional school-wise comparisons.

---

## Author

**Project:** SMARTVITALS – Student Health Analytics Dashboard

**Developer:** HRIDEEP DEBA SHARMA

**Organization:** Web.com(India) Pvt. Ltd.

**Designation:** Data Analyst & Dashboard developer (Intern)

**GitHub:** https://github.com/hrideep-code

---

*SMARTVITALS – Providing insights into student health through data.*
