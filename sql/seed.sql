-- =====================================================================
-- IronPulse Fitness Club — demo seed data (a gym in Bangladesh)
-- GENERATED from db/demo_data.py by tools/build_seed_sql.py: edit that file, not this one.
-- Dates are relative to CURDATE() so the demo always shows a mix of
-- Active, Expiring Soon and Expired subscriptions.
-- Used by the "Reset Demo Data" button and on first start.
-- =====================================================================

-- Child tables first because of the foreign keys
DELETE FROM subscriptions;
DELETE FROM members;
DELETE FROM packages;
DELETE FROM trainers;
-- users are kept: accounts created on the Users page survive a demo reset

-- ---------------------------------------------------------------------
-- Staff accounts (password = SHA2(plain, 256)); INSERT IGNORE only re-adds missing ones
-- ---------------------------------------------------------------------
INSERT IGNORE INTO users (user_id, username, password_hash, role, full_name) VALUES
(1, 'admin', SHA2('admin123', 256), 'Admin', 'Tanvir Ahmed'),
(2, 'staff', SHA2('staff123', 256), 'Staff', 'Sumaiya Akter'),
(3, 'manager', SHA2('manager123', 256), 'Manager', 'Rakibul Hasan');

-- Older versions used English placeholder names for the built-in accounts
UPDATE users SET full_name = 'Tanvir Ahmed' WHERE full_name = 'Marcus Vance (Administrator)';
UPDATE users SET full_name = 'Sumaiya Akter' WHERE full_name = 'Elena Rostova (Desk Staff)';
UPDATE users SET full_name = 'Rakibul Hasan' WHERE full_name = 'David Sterling (Operations Mgr)';

-- ---------------------------------------------------------------------
-- Trainers (monthly salary in BDT)
-- ---------------------------------------------------------------------
INSERT INTO trainers (trainer_id, full_name, phone, specialization, monthly_salary, hire_date) VALUES
(101, 'Md. Shakib Hossain', '01419951197', 'Strength & Bodybuilding', 35000.00, '2023-01-15'),
(102, 'Farzana Rahman', '01897934982', 'HIIT & Cardio Conditioning', 30000.00, '2023-03-20'),
(103, 'Arif Mahmud', '01522237345', 'CrossFit & Mobility', 32000.00, '2023-06-10'),
(104, 'Nadia Islam', '01303663250', 'Yoga & Pilates', 28000.00, '2023-08-01'),
(105, 'Kamrul Hasan Babu', '01958384946', 'Athletic Rehab & Powerlifting', 40000.00, '2022-11-05');

-- ---------------------------------------------------------------------
-- Packages (fees in Bangladeshi Taka, BDT)
-- ---------------------------------------------------------------------
INSERT INTO packages (package_id, package_name, duration_days, fee, description) VALUES
(1, 'Monthly Starter', 30, 2500.00, 'Standard 30-day gym floor access with cardio machines and free weights.'),
(2, 'Quarterly Pro', 90, 6500.00, '90-day all-access membership including locker, shower and steam room.'),
(3, 'Semi-Annual Elite', 180, 12000.00, '6 months full access with a free diet chart from our nutritionist.'),
(4, 'Annual VIP Champion', 365, 22000.00, '365 days unlimited access, personal locker, towel service and 4 guest passes.'),
(5, 'Student Flex 30', 30, 1500.00, 'Discounted 30-day access for school, college and university students (valid ID).');

-- ---------------------------------------------------------------------
-- Members
-- ---------------------------------------------------------------------
INSERT INTO members (member_id, full_name, phone, email, gender, join_date,
                     emergency_contact_name, emergency_contact_phone, trainer_id) VALUES
(1001, 'Rafiqul Islam', '01612065510', 'islam.rafiqul@outlook.com', 'Male', '2024-07-17', 'Shirin Akter', '01682691281', 101),
(1002, 'Tasnim Ferdous', '01439400700', 'tasnim22@gmail.com', 'Female', '2024-11-08', 'Abdul Ferdous', '01452962952', 102),
(1003, 'Mahmudul Hasan', '01572939527', 'mahmudul25@gmail.com', 'Male', '2024-01-10', 'Rokeya Begum', '01981150298', 103),
(1004, 'Nusrat Jahan', '01770891370', 'nusrat85@gmail.com', 'Female', '2024-12-04', 'Jahangir Alam', '01646390007', 104),
(1005, 'Sabbir Rahman', '01615019062', 'rahman.sabbir@gmail.com', 'Male', '2023-04-08', 'Hasina Rahman', '01629358766', 105),
(1006, 'Sadia Afrin', '01817687318', 'sadia.afrin@gmail.com', 'Female', '2025-11-17', 'Moinul Haque', '01313069863', 101),
(1007, 'Imran Chowdhury', '01344931917', 'imran50@gmail.com', 'Male', '2023-07-16', NULL, NULL, NULL),
(1008, 'Fatema Khatun', '01486298539', 'fatema83@gmail.com', 'Female', '2023-12-25', 'Abul Kalam', '01791749936', 103),
(1009, 'Ashikur Rahman Shuvo', '01714126878', 'ashikur.rahman@hotmail.com', 'Male', '2024-12-21', 'Selina Parvin', '01588900371', 104),
(1010, 'Mim Chowdhury', '01813788156', 'mim.chowdhury@hotmail.com', 'Female', '2024-06-27', NULL, NULL, 105),
(1011, 'Shahriar Kabir', '01778962893', 'kabir.shahriar@yahoo.com', 'Male', '2024-06-09', 'Monira Kabir', '01922951564', 101),
(1012, 'Jannatul Ferdous', '01560206616', 'ferdous.jannatul@gmail.com', 'Female', '2024-08-07', 'Golam Mostafa', '01508851096', 102),
(1013, 'Mehedi Hasan Rony', '01928486611', 'mehedi86@gmail.com', 'Male', '2025-06-28', 'Anwara Begum', '01569850417', 103),
(1014, 'Sharmin Sultana', '01699963475', 'sharmin16@gmail.com', 'Female', '2024-12-10', 'Abdus Sattar', '01897665633', 104),
(1015, 'Zahid Hasan', '01426377304', 'zahid93@outlook.com', 'Male', '2025-01-18', NULL, NULL, NULL),
(1016, 'Nafisa Tabassum', '01903578842', 'nafisa95@yahoo.com', 'Female', '2024-08-18', 'Kamal Uddin', '01828133698', 101),
(1017, 'Saiful Islam Rasel', '01798748540', 'saiful.islam@outlook.com', 'Male', '2025-12-06', 'Morium Nesa', '01749789436', 102),
(1018, 'Riya Moni', '01568196786', 'moni.riya@yahoo.com', 'Female', '2024-01-25', 'Abdur Rob', '01713775021', 103),
(1019, 'Abdullah Al Mamun', '01891366710', 'abdullah63@yahoo.com', 'Male', '2024-07-09', 'Nurjahan Begum', '01397663816', 104),
(1020, 'Lamia Akter', '01821869758', 'lamia73@hotmail.com', 'Female', '2025-09-21', NULL, NULL, 105),
(1021, 'Fahim Faysal', '01454273440', 'fahim.faysal@gmail.com', 'Male', '2025-04-18', 'Delwar Hossain', '01311393626', 101),
(1022, 'Ayesha Siddika', '01819088074', 'ayesha34@yahoo.com', 'Female', '2025-03-18', 'Mohammad Ali', '01400984686', 102),
(1023, 'Habibur Rahman', '01302656339', 'rahman.habibur@gmail.com', 'Male', '2024-04-19', 'Kulsum Begum', '01659208230', 103),
(1024, 'Sanjida Islam Lima', '01355174244', 'lima.sanjida@gmail.com', 'Female', '2023-07-16', 'Nazrul Islam', '01558662630', 104),
(1025, 'Touhidul Alam', '01838125163', 'alam.touhidul@gmail.com', 'Male', '2024-03-18', NULL, NULL, NULL),
(1026, 'Bristy Das', '01880679333', 'bristy42@yahoo.com', 'Female', '2024-12-15', 'Gopal Das', '01611147184', 101),
(1027, 'Partho Saha', '01791512874', 'saha.partho@gmail.com', 'Male', '2024-05-21', 'Shikha Rani Saha', '01415537239', 102),
(1028, 'Mousumi Rani Dey', '01689642173', 'mousumi.rani@outlook.com', 'Female', '2023-02-12', 'Bimal Chandra Dey', '01697721151', 103),
(1029, 'Nayeem Hossain', '01987609846', 'hossain.nayeem@gmail.com', 'Male', '2024-08-24', 'Rahima Khatun', '01429799741', 104),
(1030, 'Rubina Yasmin', '01357975939', 'rubina.yasmin@yahoo.com', 'Female', '2024-12-20', 'Abul Bashar', '01302015929', 105);

-- ---------------------------------------------------------------------
-- Subscriptions (payment ledger); end_date = start_date + the package's duration
-- ---------------------------------------------------------------------
INSERT INTO subscriptions (sub_id, member_id, package_id, payment_date, start_date, end_date, amount_paid, payment_method) VALUES
(5001, 1024, 1, DATE_SUB(CURDATE(), INTERVAL 195 DAY), DATE_SUB(CURDATE(), INTERVAL 195 DAY), DATE_SUB(CURDATE(), INTERVAL 165 DAY), 2500.00, 'bKash'),
(5002, 1024, 4, DATE_SUB(CURDATE(), INTERVAL 165 DAY), DATE_SUB(CURDATE(), INTERVAL 165 DAY), DATE_ADD(CURDATE(), INTERVAL 200 DAY), 22000.00, 'Nagad'),
(5003, 1017, 2, DATE_SUB(CURDATE(), INTERVAL 130 DAY), DATE_SUB(CURDATE(), INTERVAL 130 DAY), DATE_SUB(CURDATE(), INTERVAL 40 DAY), 6500.00, 'Rocket'),
(5004, 1028, 1, DATE_SUB(CURDATE(), INTERVAL 127 DAY), DATE_SUB(CURDATE(), INTERVAL 127 DAY), DATE_SUB(CURDATE(), INTERVAL 97 DAY), 2500.00, 'bKash'),
(5005, 1010, 4, DATE_SUB(CURDATE(), INTERVAL 115 DAY), DATE_SUB(CURDATE(), INTERVAL 115 DAY), DATE_ADD(CURDATE(), INTERVAL 250 DAY), 22000.00, 'Rocket'),
(5006, 1023, 2, DATE_SUB(CURDATE(), INTERVAL 108 DAY), DATE_SUB(CURDATE(), INTERVAL 108 DAY), DATE_SUB(CURDATE(), INTERVAL 18 DAY), 6500.00, 'Nagad'),
(5007, 1006, 1, DATE_SUB(CURDATE(), INTERVAL 100 DAY), DATE_SUB(CURDATE(), INTERVAL 100 DAY), DATE_SUB(CURDATE(), INTERVAL 70 DAY), 2500.00, 'bKash'),
(5008, 1028, 2, DATE_SUB(CURDATE(), INTERVAL 97 DAY), DATE_SUB(CURDATE(), INTERVAL 97 DAY), DATE_SUB(CURDATE(), INTERVAL 7 DAY), 6500.00, 'Nagad'),
(5009, 1001, 1, DATE_SUB(CURDATE(), INTERVAL 90 DAY), DATE_SUB(CURDATE(), INTERVAL 90 DAY), DATE_SUB(CURDATE(), INTERVAL 60 DAY), 2500.00, 'bKash'),
(5010, 1003, 2, DATE_SUB(CURDATE(), INTERVAL 88 DAY), DATE_SUB(CURDATE(), INTERVAL 88 DAY), DATE_ADD(CURDATE(), INTERVAL 2 DAY), 6500.00, 'bKash'),
(5011, 1022, 1, DATE_SUB(CURDATE(), INTERVAL 87 DAY), DATE_SUB(CURDATE(), INTERVAL 87 DAY), DATE_SUB(CURDATE(), INTERVAL 57 DAY), 2500.00, 'bKash'),
(5012, 1007, 5, DATE_SUB(CURDATE(), INTERVAL 85 DAY), DATE_SUB(CURDATE(), INTERVAL 85 DAY), DATE_SUB(CURDATE(), INTERVAL 55 DAY), 1500.00, 'Cash'),
(5013, 1009, 2, DATE_SUB(CURDATE(), INTERVAL 84 DAY), DATE_SUB(CURDATE(), INTERVAL 84 DAY), DATE_ADD(CURDATE(), INTERVAL 6 DAY), 6500.00, 'bKash'),
(5014, 1025, 2, DATE_SUB(CURDATE(), INTERVAL 81 DAY), DATE_SUB(CURDATE(), INTERVAL 81 DAY), DATE_ADD(CURDATE(), INTERVAL 9 DAY), 6500.00, 'bKash'),
(5015, 1004, 1, DATE_SUB(CURDATE(), INTERVAL 75 DAY), DATE_SUB(CURDATE(), INTERVAL 75 DAY), DATE_SUB(CURDATE(), INTERVAL 45 DAY), 2500.00, 'Cash'),
(5016, 1006, 3, DATE_SUB(CURDATE(), INTERVAL 70 DAY), DATE_SUB(CURDATE(), INTERVAL 70 DAY), DATE_ADD(CURDATE(), INTERVAL 110 DAY), 12000.00, 'Nagad'),
(5017, 1011, 2, DATE_SUB(CURDATE(), INTERVAL 69 DAY), DATE_SUB(CURDATE(), INTERVAL 69 DAY), DATE_ADD(CURDATE(), INTERVAL 21 DAY), 6500.00, 'Cash'),
(5018, 1027, 1, DATE_SUB(CURDATE(), INTERVAL 68 DAY), DATE_SUB(CURDATE(), INTERVAL 68 DAY), DATE_SUB(CURDATE(), INTERVAL 38 DAY), 2500.00, 'bKash'),
(5019, 1001, 4, DATE_SUB(CURDATE(), INTERVAL 60 DAY), DATE_SUB(CURDATE(), INTERVAL 60 DAY), DATE_ADD(CURDATE(), INTERVAL 305 DAY), 22000.00, 'Nagad'),
(5020, 1022, 2, DATE_SUB(CURDATE(), INTERVAL 57 DAY), DATE_SUB(CURDATE(), INTERVAL 57 DAY), DATE_ADD(CURDATE(), INTERVAL 33 DAY), 6500.00, 'Cash'),
(5021, 1002, 1, DATE_SUB(CURDATE(), INTERVAL 56 DAY), DATE_SUB(CURDATE(), INTERVAL 56 DAY), DATE_SUB(CURDATE(), INTERVAL 26 DAY), 2500.00, 'Card'),
(5022, 1007, 5, DATE_SUB(CURDATE(), INTERVAL 55 DAY), DATE_SUB(CURDATE(), INTERVAL 55 DAY), DATE_SUB(CURDATE(), INTERVAL 25 DAY), 1500.00, 'Cash'),
(5023, 1015, 1, DATE_SUB(CURDATE(), INTERVAL 55 DAY), DATE_SUB(CURDATE(), INTERVAL 55 DAY), DATE_SUB(CURDATE(), INTERVAL 25 DAY), 2500.00, 'bKash'),
(5024, 1014, 1, DATE_SUB(CURDATE(), INTERVAL 48 DAY), DATE_SUB(CURDATE(), INTERVAL 48 DAY), DATE_SUB(CURDATE(), INTERVAL 18 DAY), 2500.00, 'Nagad'),
(5025, 1004, 2, DATE_SUB(CURDATE(), INTERVAL 45 DAY), DATE_SUB(CURDATE(), INTERVAL 45 DAY), DATE_ADD(CURDATE(), INTERVAL 45 DAY), 6500.00, 'bKash'),
(5026, 1008, 1, DATE_SUB(CURDATE(), INTERVAL 42 DAY), DATE_SUB(CURDATE(), INTERVAL 42 DAY), DATE_SUB(CURDATE(), INTERVAL 12 DAY), 2500.00, 'Bank Transfer'),
(5027, 1005, 1, DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 10 DAY), 2500.00, 'Cash'),
(5028, 1019, 1, DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 10 DAY), 2500.00, 'Cash'),
(5029, 1029, 1, DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 40 DAY), DATE_SUB(CURDATE(), INTERVAL 10 DAY), 2500.00, 'Card'),
(5030, 1027, 2, DATE_SUB(CURDATE(), INTERVAL 38 DAY), DATE_SUB(CURDATE(), INTERVAL 38 DAY), DATE_ADD(CURDATE(), INTERVAL 52 DAY), 6500.00, 'bKash'),
(5031, 1012, 1, DATE_SUB(CURDATE(), INTERVAL 33 DAY), DATE_SUB(CURDATE(), INTERVAL 33 DAY), DATE_SUB(CURDATE(), INTERVAL 3 DAY), 2500.00, 'Rocket'),
(5032, 1018, 5, DATE_SUB(CURDATE(), INTERVAL 33 DAY), DATE_SUB(CURDATE(), INTERVAL 33 DAY), DATE_SUB(CURDATE(), INTERVAL 3 DAY), 1500.00, 'bKash'),
(5033, 1013, 2, DATE_SUB(CURDATE(), INTERVAL 30 DAY), DATE_SUB(CURDATE(), INTERVAL 30 DAY), DATE_ADD(CURDATE(), INTERVAL 60 DAY), 6500.00, 'Card'),
(5034, 1020, 5, DATE_SUB(CURDATE(), INTERVAL 29 DAY), DATE_SUB(CURDATE(), INTERVAL 29 DAY), DATE_ADD(CURDATE(), INTERVAL 1 DAY), 1500.00, 'bKash'),
(5035, 1026, 5, DATE_SUB(CURDATE(), INTERVAL 27 DAY), DATE_SUB(CURDATE(), INTERVAL 27 DAY), DATE_ADD(CURDATE(), INTERVAL 3 DAY), 1500.00, 'bKash'),
(5036, 1002, 1, DATE_SUB(CURDATE(), INTERVAL 26 DAY), DATE_SUB(CURDATE(), INTERVAL 26 DAY), DATE_ADD(CURDATE(), INTERVAL 4 DAY), 2500.00, 'Nagad'),
(5037, 1015, 1, DATE_SUB(CURDATE(), INTERVAL 25 DAY), DATE_SUB(CURDATE(), INTERVAL 25 DAY), DATE_ADD(CURDATE(), INTERVAL 5 DAY), 2500.00, 'Cash'),
(5038, 1014, 1, DATE_SUB(CURDATE(), INTERVAL 18 DAY), DATE_SUB(CURDATE(), INTERVAL 18 DAY), DATE_ADD(CURDATE(), INTERVAL 12 DAY), 2500.00, 'Bank Transfer'),
(5039, 1021, 5, DATE_SUB(CURDATE(), INTERVAL 15 DAY), DATE_SUB(CURDATE(), INTERVAL 15 DAY), DATE_ADD(CURDATE(), INTERVAL 15 DAY), 1500.00, 'bKash'),
(5040, 1008, 1, DATE_SUB(CURDATE(), INTERVAL 12 DAY), DATE_SUB(CURDATE(), INTERVAL 12 DAY), DATE_ADD(CURDATE(), INTERVAL 18 DAY), 2500.00, 'bKash'),
(5041, 1019, 2, DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_ADD(CURDATE(), INTERVAL 80 DAY), 6500.00, 'Bank Transfer'),
(5042, 1029, 3, DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_SUB(CURDATE(), INTERVAL 10 DAY), DATE_ADD(CURDATE(), INTERVAL 170 DAY), 12000.00, 'Nagad'),
(5043, 1030, 1, DATE_SUB(CURDATE(), INTERVAL 6 DAY), DATE_SUB(CURDATE(), INTERVAL 6 DAY), DATE_ADD(CURDATE(), INTERVAL 24 DAY), 2500.00, 'Nagad'),
(5044, 1018, 5, DATE_SUB(CURDATE(), INTERVAL 3 DAY), DATE_SUB(CURDATE(), INTERVAL 3 DAY), DATE_ADD(CURDATE(), INTERVAL 27 DAY), 1500.00, 'Cash'),
(5045, 1016, 5, DATE_ADD(CURDATE(), INTERVAL 110 DAY), DATE_ADD(CURDATE(), INTERVAL 110 DAY), DATE_ADD(CURDATE(), INTERVAL 140 DAY), 1500.00, 'bKash');

-- ---------------------------------------------------------------------
-- The inserts above fired the audit triggers; start the demo with a clean log
-- ---------------------------------------------------------------------
DELETE FROM audit_log;
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES ('system', 'DEMO_RESET', 'all', NULL, 'Demo data loaded');
