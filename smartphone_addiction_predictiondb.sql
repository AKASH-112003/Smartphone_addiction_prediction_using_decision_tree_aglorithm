create database smartphone_db;

USE smartphone_db;

CREATE TABLE smartphone_usage_records (
    student_id VARCHAR(20) PRIMARY KEY NOT NULL,
    name VARCHAR(50) NOT NULL,
    domain VARCHAR(50) NOT NULL,
    year INT NOT NULL,
    age INT NOT NULL,
    daily_screen_time_hours DECIMAL(4,2) NOT NULL,
    social_media_hours DECIMAL(4,2) NOT NULL,
    gaming_hours DECIMAL(4,2) NOT NULL,
    work_study_hours DECIMAL(4,2) NOT NULL,
    sleep_hours DECIMAL(4,2) NOT NULL,
    notifications_per_day INT NOT NULL,
    app_opens_per_day INT NOT NULL,
    weekend_screen_time DECIMAL(4,2) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    stress_level VARCHAR(10) NOT NULL,
    academic_work_impact VARCHAR(5) NOT NULL,
    addicted_label TINYINT NOT NULL
);

INSERT INTO smartphone_usage_records (
    student_id, name, domain, year, age, daily_screen_time_hours, social_media_hours,
    gaming_hours, work_study_hours, sleep_hours, notifications_per_day, app_opens_per_day,
    weekend_screen_time, gender, stress_level, academic_work_impact, addicted_label
) VALUES
('STU1005', 'Arjun Nair',      'AI & ML',        3, 28, 7.37,  1.78, 1.56, 3.38, 8.33, 210, 40,  7.85,  'Male',   'High',   'No',  0),
('STU1006', 'Sam Taylor',      'Data Science',   1, 18, 4.24,  1.61, 1.14, 0.91, 5.09, 220, 68,  7.46,  'Other',  'Low',    'Yes', 0),
('STU1008', 'Alex Morgan',     'Cybersecurity',  2, 26, 8.42,  2.57, 3.41, 1.90, 6.64, 99,  27,  8.35,  'Other',  'Medium', 'Yes', 0),
('STU1010', 'Jordan Lee',      'Robotics',       4, 34, 6.25,  2.49, 1.78, 1.34, 7.95, 124, 151, 9.72,  'Other',  'High',   'Yes', 1),
('STU1011', 'Priya Menon',     'AI & ML',        3, 30, 7.31,  3.79, 1.14, 1.92, 6.39, 182, 126, 8.63,  'Female', 'Low',    'Yes', 1),
('STU1013', 'Ananya Sharma',   'Data Analytics', 2, 27, 7.67,  3.32, 0.67, 3.17, 5.66, 239, 90,  7.88,  'Female', 'Low',    'No',  1),
('STU1014', 'Meera Krishnan',  'AI & ML',        1, 22, 2.56,  1.84, 0.09, 0.49, 5.01, 49,  100, 3.46,  'Female', 'High',   'Yes', 0),
('STU1015', 'Karthik Raja',    'Robotics',       4, 29, 11.44, 5.07, 2.43, 0.92, 6.10, 59,  23,  11.65, 'Male',   'Medium', 'No',  1),
('STU1019', 'Divya Suresh',    'Data Science',   1, 19, 7.37,  5.34, 0.36, 1.54, 4.92, 234, 138, 10.47, 'Female', 'High',   'Yes', 1),
('STU1022', 'Vikram Desai',    'Cybersecurity',  3, 31, 11.08, 4.75, 0.42, 1.39, 7.95, 112, 136, 11.93, 'Male',   'High',   'No',  1),
('STU1023', 'Casey Varghese',  'AI & ML',        4, 31, 11.57, 1.89, 2.98, 4.55, 7.12, 166, 55,  12.55, 'Other',  'High',   'Yes', 1),
('STU1030', 'Rohan Verma',     'Data Science',   2, 23, 11.23, 4.60, 3.74, 1.28, 8.77, 170, 179, 12.80, 'Male',   'Medium', 'Yes', 1),
('STU1031', 'Robin Kurian',    'Robotics',       2, 23, 8.73,  1.32, 0.92, 2.47, 4.73, 132, 104, 7.85,  'Other',  'Low',    'Yes', 0),
('STU1032', 'Taylor Joseph',   'Data Analytics', 2, 22, 10.20, 2.79, 3.08, 3.08, 8.94, 225, 50,  13.15, 'Other',  'Low',    'Yes', 1),
('STU1034', 'Sneha Pillai',    'AI & ML',        4, 32, 9.11,  5.21, 0.54, 2.44, 8.69, 186, 125, 10.73, 'Female', 'Medium', 'Yes', 1),
('STU1039', 'Nikhil Thomas',   'Cybersecurity',  4, 32, 2.49,  1.20, 0.30, 0.62, 8.70, 209, 179, 3.83,  'Male',   'Medium', 'Yes', 0),
('STU1045', 'Siddharth Rao',   'Data Science',   3, 27, 11.03, 4.49, 1.26, 0.69, 8.60, 235, 155, 11.41, 'Male',   'Medium', 'Yes', 1),
('STU1047', 'Riley Mathew',    'AI & ML',        2, 23, 8.28,  4.07, 0.11, 3.09, 5.88, 155, 16,  11.60, 'Other',  'High',   'No',  1),
('STU1050', 'Pranav Kumar',    'Robotics',       2, 22, 11.50, 2.62, 3.55, 2.06, 6.66, 34,  33,  15.16, 'Male',   'High',   'Yes', 1),
('STU1052', 'Avery George',    'Data Analytics', 2, 23, 5.31,  2.15, 1.34, 1.38, 5.45, 186, 74,  8.20,  'Other',  'Low',    'No',  1);

SELECT * FROM smartphone_usage_records;