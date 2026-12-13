# CampusConnect – MCA Python Project

A student placement and skill management web application built with Python, Flask and SQLite.

## Features
- Add and delete student profiles
- Add and delete job opportunities
- Check minimum percentage eligibility before applying
- Calculate a simple skill-match percentage
- Track application status: Applied, Selected or Rejected
- Dashboard with placement statistics
- SQLite database is created automatically with sample records

## Requirements
- Python 3.9 or later
- Internet connection for Bootstrap styling (the application itself runs locally)

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `CampusConnect_MCA_Project` folder in VS Code.
3. Open Terminal in VS Code.
4. (Recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
5. Install Flask:
   ```bash
   pip install -r requirements.txt
   ```
6. Start the project:
   ```bash
   python app.py
   ```
7. Open this address in Chrome:
   http://127.0.0.1:5000

The database file `campusconnect.db` is created automatically in the project folder.
The first run inserts sample students and jobs so you can test the project immediately.

## Important
This is an academic demonstration project. It does not include production-grade authentication,
hosting, or protection for real student personal data. Do not enter sensitive real-world information.
