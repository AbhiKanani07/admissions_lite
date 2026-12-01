DROP DATABASE IF EXISTS scl_app;
CREATE DATABASE scl_app;
USE scl_app;

CREATE TABLE Admin (
Admin_ID INTEGER PRIMARY KEY,
First_name VARCHAR(50) NOT NULL,
Last_name VARCHAR(50) NOT NULL,
Uni_Email VARCHAR(100) NOT NULL UNIQUE,
Position VARCHAR(100) NOT NULL
);

CREATE TABLE Applicants (
Applicant_ID INTEGER PRIMARY KEY,
First_name VARCHAR(50) NOT NULL,
Last_name VARCHAR(50) NOT NULL,
Email VARCHAR(100) NOT NULL UNIQUE,
HS VARCHAR(200),
Town VARCHAR(100) NOT NULL,
State VARCHAR(100) NOT NULL,
Zip CHAR(5) NOT NULL,
Address VARCHAR(200) NOT NULL
);

CREATE TABLE UniDepartments (
Department_ID INTEGER PRIMARY KEY,
Department VARCHAR(100) NOT NULL,
School_study VARCHAR(100) NOT NULL
);

CREATE TABLE AppDegree (
Degree_ID INTEGER PRIMARY KEY,
Degree_name VARCHAR(100) NOT NULL,
Department_ID INTEGER NOT NULL,
Study_Level ENUM ('Undergraduate', 'Graduate') NOT NULL,
FOREIGN KEY (Department_ID) REFERENCES UniDepartments(Department_ID)
ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE IncomingApps (
app_ID INTEGER PRIMARY KEY,
Applicant_ID INTEGER NOT NULL,
Year_apply INTEGER NOT NULL,
Admin_ID INTEGER NULL,
Degree_ID INTEGER NOT NULL,
App_status ENUM('Accepted', 'Rejected', 'Pending') NOT NULL DEFAULT 'Pending',
FOREIGN KEY (Applicant_ID) REFERENCES Applicants(Applicant_ID),
FOREIGN KEY (Degree_ID) REFERENCES AppDegree(Degree_ID),
FOREIGN KEY (Admin_ID) REFERENCES Admin(Admin_ID),
UNIQUE (Applicant_ID, Degree_ID, Year_apply),
CHECK (Year_apply BETWEEN 2000 and 2100)
);

CREATE TABLE TestScores (
Test_Score_ID INTEGER PRIMARY KEY,
Test_Name VARCHAR(25) NOT NULL,
Score INTEGER NOT NULL,
application_ID INTEGER NOT NULL,
FOREIGN KEY (application_ID) REFERENCES IncomingApps(app_id)
ON UPDATE CASCADE ON DELETE CASCADE,
UNIQUE (application_ID, Test_Name)
);

CREATE TABLE Payment (
Payment_id INTEGER PRIMARY KEY,
Payment_type VARCHAR(100) NOT NULL,
Amount DECIMAL(10, 2) NOT NULL,
App_id INTEGER NOT NULL,
Payment_status ENUM('Successful', 'Pending') NOT NULL DEFAULT 'Pending',
FOREIGN KEY (app_id) REFERENCES IncomingApps(app_id)
ON UPDATE CASCADE ON DELETE CASCADE,
CHECK (Amount >= 0)
);

CREATE INDEX idx_apps_year_status ON IncomingApps (Year_apply, App_status);
CREATE INDEX idx_applicants_name ON Applicants (Last_name, First_name);
CREATE INDEX idx_applicants_state ON Applicants (State);
CREATE INDEX idx_payment_status ON Payment (Payment_status);

ALTER TABLE TestScores ADD CONSTRAINT chk_score_range CHECK (
   (Test_Name = 'SAT'   AND Score BETWEEN 400 AND 1600)
OR (Test_Name = 'ACT'   AND Score BETWEEN 1 AND 36)
OR (Test_Name = 'GRE'   AND Score BETWEEN 260 AND 340)
OR (Test_Name = 'GMAT'  AND Score BETWEEN 200 AND 800)
OR (Test_Name = 'TOEFL' AND Score BETWEEN 0 AND 120)
);

INSERT INTO Admin (Admin_ID, First_name, Last_name, Uni_Email, Position) VALUES
(1, 'Karen',  'Mitchell', 'kmitchell@pitt.edu', 'Director of Admissions'),
(2, 'James',  'Patel',    'jpatel@pitt.edu',    'Senior Admissions Counselor'),
(3, 'Maria',  'Lopez',    'mlopez@pitt.edu',    'Admissions Counselor'),
(4, 'Daniel', 'Kim',      'dkim@pitt.edu',      'Graduate Admissions Coordinator'),
(5, 'Rachel', 'Brooks',   'rbrooks@pitt.edu',   'Admissions Counselor');

INSERT INTO UniDepartments (Department_ID, Department, School_study) VALUES
(1, 'Computer Science',       'School of Computing and Information'),
(2, 'Information Science',    'School of Computing and Information'),
(3, 'Mechanical Engineering', 'Swanson School of Engineering'),
(4, 'Electrical Engineering', 'Swanson School of Engineering'),
(5, 'Finance',                'College of Business Administration'),
(6, 'Biology',                'Dietrich School of Arts and Sciences');

INSERT INTO AppDegree (Degree_ID, Degree_name, Department_ID, Study_Level) VALUES
(101, 'BS Computer Science',       1, 'Undergraduate'),
(102, 'MS Computer Science',       1, 'Graduate'),
(103, 'BS Information Science',    2, 'Undergraduate'),
(104, 'MS Information Science',    2, 'Graduate'),
(105, 'BS Mechanical Engineering', 3, 'Undergraduate'),
(106, 'MS Electrical Engineering', 4, 'Graduate'),
(107, 'BS Electrical Engineering', 4, 'Undergraduate'),
(108, 'BS Finance',                5, 'Undergraduate'),
(109, 'MBA',                       5, 'Graduate'),
(110, 'BS Biology',                6, 'Undergraduate');

INSERT INTO Applicants (Applicant_ID, First_name, Last_name, Email, HS, Town, State, Zip, Address) VALUES
(1001, 'Emily',    'Carter',    'emily.carter@gmail.com',    'Central Catholic High School',      'Pittsburgh',      'PA', '15213', '412 Forbes Ave'),
(1002, 'Jacob',    'Nguyen',    'jacob.nguyen@gmail.com',    'North Allegheny Senior High School','Wexford',         'PA', '15090', '18 Orchard Ln'),
(1003, 'Sophia',   'Ramirez',   'sophia.ramirez@yahoo.com',  'Shaker Heights High School',        'Shaker Heights',  'OH', '44120', '2201 Lee Rd'),
(1004, 'Liam',     'Murphy',    'liam.murphy@gmail.com',     'Upper St. Clair High School',       'Pittsburgh',      'PA', '15241', '77 Brookside Dr'),
(1005, 'Ava',      'Thompson',  'ava.thompson@outlook.com',  'Princeton High School',             'Princeton',       'NJ', '08540', '15 Witherspoon St'),
(1006, 'Noah',     'Williams',  'noah.williams@gmail.com',   'State College Area High School',    'State College',   'PA', '16801', '903 Westerly Pkwy'),
(1007, 'Mia',      'Chen',      'mia.chen@gmail.com',        'Bronx High School of Science',      'Bronx',           'NY', '10468', '75 W 205th St'),
(1008, 'Ethan',    'Brown',     'ethan.brown@yahoo.com',     'Mt. Lebanon High School',           'Pittsburgh',      'PA', '15228', '155 Cochran Rd'),
(1009, 'Olivia',   'Davis',     'olivia.davis@gmail.com',    'Walt Whitman High School',          'Bethesda',        'MD', '20817', '7100 Whittier Blvd'),
(1010, 'Lucas',    'Garcia',    'lucas.garcia@gmail.com',    'Thomas Jefferson High School',      'Alexandria',      'VA', '22312', '6560 Braddock Rd'),
(1011, 'Isabella', 'Patel',     'isabella.patel@outlook.com','Naperville North High School',      'Naperville',      'IL', '60563', '899 N Mill St'),
(1012, 'Mason',    'Wilson',    'mason.wilson@gmail.com',    'Erie High School',                  'Erie',            'PA', '16501', '1511 Peach St'),
(1013, 'Priya',    'Sharma',    'priya.sharma@gmail.com',    'Edison High School',                'Edison',          'NJ', '08817', '50 Boulevard of Eagles'),
(1014, 'Daniel',   'Okafor',    'daniel.okafor@gmail.com',   'Columbus Alternative High School',  'Columbus',        'OH', '43211', '2632 McGuffey Rd'),
(1015, 'Chloe',    'Anderson',  'chloe.anderson@yahoo.com',  'Lower Merion High School',          'Ardmore',         'PA', '19003', '315 E Montgomery Ave'),
(1016, 'Ryan',     'Kowalski',  'ryan.kowalski@gmail.com',   'Hempfield Area High School',        'Greensburg',      'PA', '15601', '4347 State Route 136'),
(1017, 'Wei',      'Zhang',     'wei.zhang@gmail.com',       'Lynbrook High School',              'San Jose',        'CA', '95129', '1280 Johnson Ave'),
(1018, 'Hannah',   'Schultz',   'hannah.schultz@outlook.com','Fox Chapel Area High School',       'Pittsburgh',      'PA', '15238', '611 Field Club Rd'),
(1019, 'Arjun',    'Mehta',     'arjun.mehta@gmail.com',     'Stuyvesant High School',            'New York',        'NY', '10282', '345 Chambers St'),
(1020, 'Grace',    'Lee',       'grace.lee@gmail.com',       'Cherry Hill High School East',      'Cherry Hill',     'NJ', '08003', '1750 Kresson Rd');

INSERT INTO IncomingApps (app_ID, Applicant_ID, Year_apply, Admin_ID, Degree_ID, App_status) VALUES
(5001, 1001, 2026, 2,    101, 'Pending'),
(5002, 1001, 2026, NULL, 103, 'Pending'),
(5003, 1002, 2025, 3,    105, 'Accepted'),
(5004, 1003, 2025, 2,    101, 'Rejected'),
(5005, 1003, 2026, 2,    101, 'Pending'),
(5006, 1004, 2025, 5,    108, 'Accepted'),
(5007, 1005, 2024, 3,    110, 'Accepted'),
(5008, 1006, 2024, 5,    107, 'Rejected'),
(5009, 1006, 2025, 3,    105, 'Accepted'),
(5010, 1007, 2026, NULL, 103, 'Pending'),
(5011, 1008, 2024, 2,    101, 'Accepted'),
(5012, 1009, 2026, 5,    108, 'Pending'),
(5013, 1010, 2025, 3,    110, 'Rejected'),
(5014, 1011, 2026, NULL, 105, 'Pending'),
(5015, 1012, 2025, 2,    101, 'Accepted'),
(5016, 1013, 2025, 4,    102, 'Accepted'),
(5017, 1014, 2024, 4,    104, 'Accepted'),
(5018, 1015, 2026, 4,    106, 'Pending'),
(5019, 1016, 2025, 1,    109, 'Rejected'),
(5020, 1016, 2026, 1,    109, 'Pending'),
(5021, 1017, 2026, NULL, 102, 'Pending'),
(5022, 1018, 2025, 4,    104, 'Rejected'),
(5023, 1019, 2024, 4,    106, 'Accepted'),
(5024, 1020, 2024, 1,    102, 'Rejected'),
(5025, 1020, 2024, 4,    104, 'Accepted');

INSERT INTO TestScores (Test_Score_ID, Test_Name, Score, application_ID) VALUES
(1,  'SAT',   1450, 5001), (2,  'SAT',   1450, 5002),
(3,  'SAT',   1380, 5003), (4,  'SAT',   1210, 5004),
(5,  'SAT',   1320, 5005), (6,  'SAT',   1400, 5006),
(7,  'SAT',   1490, 5007), (8,  'SAT',   1150, 5008),
(9,  'SAT',   1360, 5009), (10, 'SAT',   1290, 5010),
(11, 'TOEFL', 102,  5010), (12, 'SAT',   1520, 5011),
(13, 'SAT',   1340, 5012), (14, 'SAT',   1180, 5013),
(15, 'SAT',   1300, 5014), (16, 'TOEFL', 95,   5014),
(17, 'SAT',   1470, 5015), (18, 'GRE',   325,  5016),
(19, 'TOEFL', 108,  5016), (20, 'GRE',   318,  5017),
(21, 'GRE',   330,  5018), (22, 'GMAT',  610,  5019),
(23, 'GMAT',  680,  5020), (24, 'GRE',   312,  5021),
(25, 'TOEFL', 99,   5021), (26, 'GRE',   301,  5022),
(27, 'GRE',   334,  5023), (28, 'GRE',   296,  5024),
(29, 'GRE',   296,  5025);

INSERT INTO Payment (Payment_id, Payment_type, Amount, App_id, Payment_status) VALUES
(1,  'Credit Card', 45.00, 5001, 'Successful'),
(2,  'Credit Card', 45.00, 5002, 'Pending'),
(3,  'Debit Card',  45.00, 5003, 'Successful'),
(4,  'PayPal',      45.00, 5004, 'Successful'),
(5,  'Fee Waiver',   0.00, 5005, 'Successful'),
(6,  'Credit Card', 45.00, 5006, 'Successful'),
(7,  'Debit Card',  45.00, 5007, 'Successful'),
(8,  'Credit Card', 45.00, 5008, 'Successful'),
(9,  'PayPal',      45.00, 5009, 'Successful'),
(10, 'Credit Card', 45.00, 5010, 'Pending'),
(11, 'Debit Card',  45.00, 5011, 'Successful'),
(12, 'Credit Card', 45.00, 5012, 'Successful'),
(13, 'Fee Waiver',   0.00, 5013, 'Successful'),
(14, 'PayPal',      45.00, 5014, 'Pending'),
(15, 'Credit Card', 45.00, 5015, 'Successful'),
(16, 'Credit Card', 50.00, 5016, 'Successful'),
(17, 'Debit Card',  50.00, 5017, 'Successful'),
(18, 'Credit Card', 50.00, 5018, 'Successful'),
(19, 'PayPal',      50.00, 5019, 'Successful'),
(20, 'Credit Card', 50.00, 5020, 'Pending'),
(21, 'Credit Card', 50.00, 5021, 'Pending'),
(22, 'Debit Card',  50.00, 5022, 'Successful'),
(23, 'Credit Card', 50.00, 5023, 'Successful'),
(24, 'PayPal',      50.00, 5024, 'Successful'),
(25, 'Credit Card', 50.00, 5025, 'Successful');
