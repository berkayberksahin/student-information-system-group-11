DROP TABLE IF EXISTS user_account, enrollment, section, classroom,
                     semester, course, student, instructor, department CASCADE;

CREATE TABLE department (
    department_id   SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,
    building        VARCHAR(50)  NOT NULL,
    phone           VARCHAR(20)
);

CREATE TABLE instructor (
    instructor_id   SERIAL PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    title           VARCHAR(30)  NOT NULL DEFAULT 'Lecturer'
                    CHECK (title IN ('Professor','Associate Professor','Assistant Professor','Lecturer')),
    department_id   INT NOT NULL REFERENCES department(department_id) ON DELETE RESTRICT
);

CREATE TABLE student (
    student_id      SERIAL PRIMARY KEY,
    student_number  VARCHAR(15)  NOT NULL UNIQUE,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(100) NOT NULL UNIQUE,
    birth_date      DATE         NOT NULL CHECK (birth_date > DATE '1950-01-01'),
    enrollment_year INT          NOT NULL CHECK (enrollment_year BETWEEN 2000 AND 2100),
    department_id   INT NOT NULL REFERENCES department(department_id) ON DELETE RESTRICT,
    advisor_id      INT REFERENCES instructor(instructor_id) ON DELETE SET NULL
);

CREATE TABLE course (
    course_id       SERIAL PRIMARY KEY,
    course_code     VARCHAR(15)  NOT NULL UNIQUE,
    title           VARCHAR(120) NOT NULL,
    credits         INT          NOT NULL CHECK (credits BETWEEN 1 AND 10),
    department_id   INT NOT NULL REFERENCES department(department_id) ON DELETE RESTRICT
);

CREATE TABLE semester (
    semester_id     SERIAL PRIMARY KEY,
    name            VARCHAR(30)  NOT NULL UNIQUE,
    start_date      DATE         NOT NULL,
    end_date        DATE         NOT NULL,
    CHECK (end_date > start_date)
);

CREATE TABLE classroom (
    classroom_id    SERIAL PRIMARY KEY,
    building        VARCHAR(50)  NOT NULL,
    room_number     VARCHAR(10)  NOT NULL,
    capacity        INT          NOT NULL CHECK (capacity > 0),
    UNIQUE (building, room_number)
);

CREATE TABLE section (
    section_id      SERIAL PRIMARY KEY,
    course_id       INT NOT NULL REFERENCES course(course_id)          ON DELETE CASCADE,
    semester_id     INT NOT NULL REFERENCES semester(semester_id)      ON DELETE CASCADE,
    instructor_id   INT NOT NULL REFERENCES instructor(instructor_id)  ON DELETE RESTRICT,
    classroom_id    INT NOT NULL REFERENCES classroom(classroom_id)    ON DELETE RESTRICT,
    section_no      INT NOT NULL CHECK (section_no > 0),
    day_of_week     VARCHAR(9) NOT NULL
                    CHECK (day_of_week IN ('Monday','Tuesday','Wednesday','Thursday','Friday')),
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    UNIQUE (course_id, semester_id, section_no),
    CHECK (end_time > start_time)
);

CREATE TABLE enrollment (
    enrollment_id   SERIAL PRIMARY KEY,
    student_id      INT NOT NULL REFERENCES student(student_id) ON DELETE CASCADE,
    section_id      INT NOT NULL REFERENCES section(section_id) ON DELETE CASCADE,
    enrolled_on     DATE NOT NULL DEFAULT CURRENT_DATE,
    grade_letter    VARCHAR(2)
                    CHECK (grade_letter IN ('AA','BA','BB','CB','CC','DC','DD','FD','FF')),
    UNIQUE (student_id, section_id)
);

CREATE TABLE user_account (
    user_id         SERIAL PRIMARY KEY,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            VARCHAR(12)  NOT NULL CHECK (role IN ('admin','instructor','student')),
    student_id      INT UNIQUE REFERENCES student(student_id)       ON DELETE CASCADE,
    instructor_id   INT UNIQUE REFERENCES instructor(instructor_id) ON DELETE CASCADE,
    CHECK (
        (role = 'student'    AND student_id IS NOT NULL AND instructor_id IS NULL) OR
        (role = 'instructor' AND instructor_id IS NOT NULL AND student_id IS NULL) OR
        (role = 'admin'      AND student_id IS NULL AND instructor_id IS NULL)
    )
);

CREATE INDEX idx_student_department ON student(department_id);
CREATE INDEX idx_enrollment_section ON enrollment(section_id);
CREATE INDEX idx_section_instructor ON section(instructor_id);

CREATE OR REPLACE FUNCTION grade_point(letter VARCHAR) RETURNS NUMERIC AS $$
    SELECT CASE letter
        WHEN 'AA' THEN 4.0 WHEN 'BA' THEN 3.5 WHEN 'BB' THEN 3.0
        WHEN 'CB' THEN 2.5 WHEN 'CC' THEN 2.0 WHEN 'DC' THEN 1.5
        WHEN 'DD' THEN 1.0 WHEN 'FD' THEN 0.5 WHEN 'FF' THEN 0.0
    END;
$$ LANGUAGE SQL IMMUTABLE;
