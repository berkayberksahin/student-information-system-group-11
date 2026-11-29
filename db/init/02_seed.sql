INSERT INTO department (name, building, phone) VALUES
('Computer Engineering',              'Engineering Block A', '312-586-8001'),
('Electrical-Electronics Engineering','Engineering Block B', '312-586-8002'),
('Industrial Engineering',            'Engineering Block C', '312-586-8003'),
('Mechanical Engineering',            'Engineering Block D', '312-586-8004'),
('Mathematics',                       'Science Block',       '312-586-8005');

INSERT INTO instructor (first_name, last_name, email, title, department_id) VALUES
('Ahmet',  'Yilmaz', 'ahmet.yilmaz@atilim.edu.tr',  'Professor',           1),
('Elif',   'Demir',  'elif.demir@atilim.edu.tr',    'Associate Professor', 1),
('Mehmet', 'Kaya',   'mehmet.kaya@atilim.edu.tr',   'Assistant Professor', 2),
('Zeynep', 'Arslan', 'zeynep.arslan@atilim.edu.tr', 'Lecturer',            3),
('Can',    'Ozturk', 'can.ozturk@atilim.edu.tr',    'Professor',           5),
('Selin',  'Aydin',  'selin.aydin@atilim.edu.tr',   'Associate Professor', 4);

INSERT INTO student (student_number, first_name, last_name, email, birth_date, enrollment_year, department_id, advisor_id) VALUES
('20230001', 'Emre',   'Sahin',   'sahin.emre@student.atilim.edu.tr',   '2004-03-15', 2023, 1, 1),
('20230002', 'Ayse',   'Korkmaz', 'korkmaz.ayse@student.atilim.edu.tr', '2004-07-22', 2023, 1, 1),
('20240003', 'Burak',  'Celik',   'celik.burak@student.atilim.edu.tr',  '2005-01-09', 2024, 1, 2),
('20240004', 'Deniz',  'Yildiz',  'yildiz.deniz@student.atilim.edu.tr', '2005-11-30', 2024, 1, 2),
('20230005', 'Fatma',  'Polat',   'polat.fatma@student.atilim.edu.tr',  '2004-05-18', 2023, 3, 4),
('20230006', 'Gizem',  'Aksoy',   'aksoy.gizem@student.atilim.edu.tr',  '2004-09-02', 2023, 2, 3),
('20240007', 'Hakan',  'Tekin',   'tekin.hakan@student.atilim.edu.tr',  '2005-02-27', 2024, 4, 6),
('20240008', 'Irem',   'Kurt',    'kurt.irem@student.atilim.edu.tr',    '2005-06-14', 2024, 2, 3),
('20250009', 'Kerem',  'Bulut',   'bulut.kerem@student.atilim.edu.tr',  '2006-04-03', 2025, 1, 2),
('20250010', 'Leyla',  'Erdogan', 'erdogan.leyla@student.atilim.edu.tr','2006-08-21', 2025, 3, 4);

INSERT INTO course (course_code, title, credits, department_id) VALUES
('CMPE231', 'Data Structures',                   4, 1),
('CMPE323', 'Operating Systems',                 4, 1),
('CMPE341', 'Database Design and Management',    3, 1),
('EE201',   'Circuit Theory',                    4, 2),
('IE220',   'Operations Research',               3, 3),
('ME201',   'Thermodynamics',                    3, 4),
('MATH153', 'Calculus I',                        4, 5),
('MATH154', 'Calculus II',                       4, 5);

INSERT INTO semester (name, start_date, end_date) VALUES
('2025-2026 Fall',   '2025-09-22', '2026-01-16'),
('2025-2026 Spring', '2026-02-16', '2026-06-05'),
('2026-2027 Fall',   '2026-09-21', '2027-01-15');

INSERT INTO classroom (building, room_number, capacity) VALUES
('Block A', 'A101', 60),
('Block A', 'A102', 40),
('Block B', 'B201', 80),
('Block C', 'L1',   30);

INSERT INTO section (course_id, semester_id, instructor_id, classroom_id, section_no, day_of_week, start_time, end_time) VALUES
(1, 1, 1, 1, 1, 'Monday',    '09:00', '11:50'),
(7, 1, 5, 3, 1, 'Tuesday',   '09:00', '11:50'),
(4, 2, 3, 2, 1, 'Wednesday', '09:00', '11:50'),
(8, 2, 5, 3, 1, 'Thursday',  '13:00', '15:50'),
(3, 3, 2, 2, 1, 'Wednesday', '13:00', '15:50'),
(2, 3, 1, 1, 1, 'Thursday',  '09:00', '11:50'),
(3, 3, 2, 2, 2, 'Friday',    '09:00', '11:50'),
(5, 3, 4, 3, 1, 'Monday',    '13:00', '15:50'),
(6, 3, 6, 4, 1, 'Tuesday',   '13:00', '15:50');

INSERT INTO enrollment (student_id, section_id, enrolled_on, grade_letter) VALUES
(1, 1, '2025-09-20', 'AA'),
(2, 1, '2025-09-20', 'BB'),
(3, 1, '2025-09-21', 'CC'),
(4, 1, '2025-09-21', 'BA'),
(1, 2, '2025-09-20', 'BA'),
(2, 2, '2025-09-20', 'CB'),
(5, 2, '2025-09-22', 'FF'),
(3, 3, '2026-02-14', 'BB'),
(6, 3, '2026-02-14', 'AA'),
(1, 4, '2026-02-15', 'AA'),
(2, 4, '2026-02-15', 'BB'),
(5, 4, '2026-02-16', 'DC'),
(1, 5, '2026-09-19', NULL),
(2, 5, '2026-09-19', NULL),
(3, 5, '2026-09-20', NULL),
(4, 5, '2026-09-20', NULL),
(1, 6, '2026-09-19', NULL),
(2, 6, '2026-09-19', NULL),
(4, 6, '2026-09-20', NULL),
(3, 8, '2026-09-20', NULL),
(5, 8, '2026-09-20', NULL),
(6, 9, '2026-09-20', NULL),
(7, 9, '2026-09-20', NULL),
(8, 7, '2026-09-20', NULL),
(9, 7, '2026-09-21', NULL),
(10, 7, '2026-09-21', NULL);

INSERT INTO user_account (username, password_hash, role, student_id, instructor_id) VALUES
('admin',      'pbkdf2:sha256:1000000$ndCh7DSQqjMfezl8$245b427b664366ea74718fd1e3232d5283c05f100df135499ad5b59a6d56c9a4', 'admin',      NULL, NULL),
('instructor', 'pbkdf2:sha256:1000000$wTTlYP9VWFsngC0D$4c7ccdd63abcf52d95f3a4bc8e209b160a8154581f3af3b0494fee92c0e227a0', 'instructor', NULL, 2),
('student',    'pbkdf2:sha256:1000000$ty5kVkYieTOxoCOy$4880a45a21e05415adf7ca965ea5ec634a6c253bd8e0b7bb339b79040416a64c', 'student',    1,    NULL);
