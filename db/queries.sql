SELECT s.student_number,
       s.first_name || ' ' || s.last_name AS student,
       c.course_code,
       c.title,
       i.first_name || ' ' || i.last_name AS instructor,
       cl.building || ' ' || cl.room_number AS classroom,
       sec.day_of_week,
       sec.start_time
FROM enrollment e
JOIN student    s   ON s.student_id    = e.student_id
JOIN section    sec ON sec.section_id  = e.section_id
JOIN course     c   ON c.course_id     = sec.course_id
JOIN semester   sm  ON sm.semester_id  = sec.semester_id
JOIN instructor i   ON i.instructor_id = sec.instructor_id
JOIN classroom  cl  ON cl.classroom_id = sec.classroom_id
WHERE sm.name = '2026-2027 Fall'
ORDER BY c.course_code, s.last_name;

SELECT d.name AS department,
       COUNT(DISTINCT s.student_id) AS students_with_grades,
       COUNT(e.enrollment_id)       AS graded_enrollments,
       ROUND(AVG(grade_point(e.grade_letter)), 2) AS avg_grade_point
FROM department d
JOIN student    s ON s.department_id = d.department_id
JOIN enrollment e ON e.student_id    = s.student_id
WHERE e.grade_letter IS NOT NULL
GROUP BY d.name
ORDER BY avg_grade_point DESC;

SELECT s.student_number,
       s.first_name || ' ' || s.last_name AS student,
       ROUND(AVG(grade_point(e.grade_letter)), 2) AS avg_grade_point
FROM student s
JOIN enrollment e ON e.student_id = s.student_id
WHERE e.grade_letter IS NOT NULL
GROUP BY s.student_id, s.student_number, s.first_name, s.last_name
HAVING AVG(grade_point(e.grade_letter)) > (SELECT AVG(grade_point(grade_letter))
                   FROM enrollment
                   WHERE grade_letter IS NOT NULL)
ORDER BY avg_grade_point DESC;
