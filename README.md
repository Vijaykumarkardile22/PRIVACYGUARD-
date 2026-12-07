# 🛡️ Privacy Guard

### Digital Footprint and Privacy Risk Assessment System
## 🌐 Live Demo

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://privacyguard-vijay.streamlit.app/)

[Launch Privacy Guard](https://privacyguard-vijay.streamlit.app/)

**Note:** The live demo uses fictional email addresses, simulated breach results and temporary session-based assessment history. The original API and SQLite implementation is available in the main branch.

## 📌 Project Overview

Privacy Guard is a Python-based cybersecurity application designed to help users understand their digital footprint and assess privacy risks. It combines email breach detection, rule-based risk assessment, interactive dashboards, and personalized security recommendations.

## 🚀 Key Features

- Email breach detection using XposedOrNot API
- Digital footprint self-assessment
- Privacy risk score from 0 to 100
- LOW, MEDIUM and HIGH risk classification
- Personalized security recommendations
- Interactive dashboard and data visualization
- Scan history management
- SQLite database integration
- Consent-based email breach checking
- Masked email storage

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | User interface |
| SQLite | Database management |
| Pandas | Data processing |
| Plotly | Data visualization |
| Requests | API integration |
| XposedOrNot API | Email breach detection |
| HTML & CSS | Interface styling |

## 📂 Project Structure

```
PRIVACYGUARD-/
├── backend/
│   ├── __init__.py
│   ├── breach_checker.py
│   ├── database.py
│   └── risk_engine.py
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ System Workflow

1. User enters an email address.
2. User provides authorization and consent.
3. The system checks indexed email breach records.
4. The risk engine evaluates digital exposure indicators.
5. The system calculates a privacy risk score.
6. Personalized security recommendations are generated.
7. Assessment results are stored in the local database.
8. Results are displayed through an interactive dashboard.

## 📊 Risk Classification

| Risk Score | Risk Level |
|---|---|
| 0–29 | 🟢 LOW |
| 30–59 | 🟡 MEDIUM |
| 60–100 | 🔴 HIGH |

## 💻 Installation and Execution

Clone the repository:

```bash
git clone https://github.com/Vijaykumarkardile22/PRIVACYGUARD-.git
```

Navigate to the project directory:

```bash
cd PRIVACYGUARD-
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Open the application in your browser:

```
http://localhost:8501
```

## 🖥️ Application Modules

- Overview Dashboard
- New Privacy Assessment
- Email Breach Detection
- Risk Analysis and Recommendations
- Scan History
- Project Details

## 🔐 Privacy and Security

- Consent-based email checking
- Masked email identifiers
- No password collection
- Local database storage
- Cybersecurity awareness and education

## ⚠️ Limitations

This project is a cybersecurity awareness prototype. Risk scores are based on rule-based heuristics. No detected breach does not guarantee that an email is secure. The current application does not implement user authentication.

## 🔮 Future Enhancements

- User authentication
- Additional breach detection APIs
- Downloadable privacy assessment reports
- Advanced risk analysis
- Cloud deployment
- Enhanced dashboard visualization

## 👨‍💻 Developer

**Vijaykumar Kardile**

GitHub: [Vijaykumarkardile22](https://github.com/Vijaykumarkardile22)

## 🌐 External API

[XposedOrNot](https://xposedornot.com/)

---

⭐ Star this repository if you find this project useful.

## 📸 Application Screenshots

### 1. Privacy Guard Dashboard

![Dashboard](screenshots/1.jpeg)

### 2. Risk Analytics and Visualization

![Risk Analytics](screenshots/WhatsApp%20Image%202026-12-04%20at%2012.08.18%20AM.jpeg)

### 3. Privacy Assessment

![Privacy Assessment](screenshots/WhatsApp%20Image%202026-12-04%20at%2012.08.35%20AM.jpeg)

### 4. Project Architecture

![Project Architecture](screenshots/WhatsApp%20Image%202026-12-04%20at%2012.09.27%20AM.jpeg)

