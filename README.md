# Pitt Admissions (INFSCI 1500 project)

## Run it

1. In MySQL Workbench, open setup.sql and run it. This deletes and rebuilds the scl_app database with all tables, indexes, and sample data.
2. Open app.py and put your MySQL password in the DB line near the top.
3. In a terminal in this folder: pip install -r requirements.txt
4. Then: python app.py
5. Open http://127.0.0.1:5000

## Pages and who explains them in the demo

Person 1: Search and statistics
- Applications (/) : search by name, status, and year. Covers "customer browsing."
- Statistics (/stats) : four GROUP BY queries, including one with HAVING. Covers "aggregation and grouping."

Person 2: Adding records
- Add applicant (/applicant/new)
- Start application (/application/new)
Covers "update transactions."

Person 3: Application page and error checking
- Application detail (/application/<id>) : set a decision and reviewer, add test scores, record payments.
Covers "error checking."

## Errors the system catches

- Missing required fields, an email without @, a ZIP that isn't 5 digits
- A duplicate email (blocked by the UNIQUE constraint on Applicants.Email)
- Applying twice to the same program in one year (blocked by UNIQUE on Applicant_ID, Degree_ID, Year_apply)
- An application year outside 2000 to 2100
- Accepting or rejecting an application before the fee is paid
- A test score outside the test's range
- Two scores for the same test on one application (blocked by UNIQUE on application_ID, Test_Name)

All queries use %s placeholders, which prevents SQL injection.
