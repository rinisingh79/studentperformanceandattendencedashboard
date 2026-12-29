-- Oracle SQL schema for Student Performance and Attendance Dashboard.
-- Import cleaned CSV files into the matching tables before running analysis.

CREATE TABLE students (
    student_id   VARCHAR2(10) PRIMARY KEY,
    student_name VARCHAR2(100) NOT NULL,
    gender       VARCHAR2(20),
    department   VARCHAR2(10) NOT NULL,
    semester     NUMBER(2) NOT NULL,
    section      VARCHAR2(5),
    email        VARCHAR2(150)
);

CREATE TABLE attendance (
    student_id       VARCHAR2(10) NOT NULL,
    semester         NUMBER(2) NOT NULL,
    classes_held     NUMBER(4) CHECK (classes_held > 0),
    classes_attended NUMBER(4) CHECK (classes_attended >= 0),
    attendance_pct   NUMBER(5,2),
    CONSTRAINT pk_attendance PRIMARY KEY (student_id, semester),
    CONSTRAINT fk_att_student FOREIGN KEY (student_id) REFERENCES students(student_id),
    CONSTRAINT ck_att_count CHECK (classes_attended <= classes_held)
);

CREATE TABLE marks (
    student_id   VARCHAR2(10) NOT NULL,
    subject_code VARCHAR2(10) NOT NULL,
    subject_name VARCHAR2(100),
    marks        NUMBER(5,2),
    max_marks    NUMBER(5,2) DEFAULT 100,
    CONSTRAINT pk_marks PRIMARY KEY (student_id, subject_code),
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id) REFERENCES students(student_id),
    CONSTRAINT ck_marks_range CHECK (marks IS NULL OR (marks >= 0 AND marks <= max_marks))
);

CREATE OR REPLACE VIEW vw_student_overall AS
SELECT s.student_id, s.student_name, s.department, s.semester,
       a.attendance_pct,
       AVG(m.marks) AS overall_avg,
       CASE
           WHEN AVG(m.marks) IS NULL THEN 'Not Available'
           WHEN AVG(m.marks) >= 40 THEN 'Pass'
           ELSE 'Fail'
       END AS pass_fail,
       CASE WHEN a.attendance_pct < 75 THEN 'Y' ELSE 'N' END AS low_attendance,
       CASE WHEN a.attendance_pct < 75 AND AVG(m.marks) < 50 THEN 'Y' ELSE 'N' END AS at_risk
FROM students s
LEFT JOIN attendance a ON a.student_id = s.student_id AND a.semester = s.semester
LEFT JOIN marks m ON m.student_id = s.student_id
GROUP BY s.student_id, s.student_name, s.department, s.semester, a.attendance_pct;

-- KPI queries
SELECT COUNT(*) AS total_students, ROUND(AVG(overall_avg), 2) AS average_marks,
       ROUND(AVG(attendance_pct), 2) AS average_attendance
FROM vw_student_overall;

SELECT pass_fail, COUNT(*) AS student_count
FROM vw_student_overall GROUP BY pass_fail;

SELECT student_id, student_name, attendance_pct, overall_avg
FROM vw_student_overall
WHERE attendance_pct < 75 AND overall_avg < 50
ORDER BY overall_avg;

SELECT department, ROUND(AVG(overall_avg), 2) AS department_average,
       COUNT(*) AS student_count
FROM vw_student_overall
GROUP BY department ORDER BY department;

SELECT subject_code, subject_name, ROUND(AVG(marks), 2) AS subject_average
FROM marks GROUP BY subject_code, subject_name ORDER BY subject_code;

CREATE OR REPLACE FUNCTION fn_assign_grade(p_avg NUMBER) RETURN VARCHAR2 IS
BEGIN
    IF p_avg IS NULL THEN RETURN 'NA';
    ELSIF p_avg >= 90 THEN RETURN 'A+';
    ELSIF p_avg >= 80 THEN RETURN 'A';
    ELSIF p_avg >= 70 THEN RETURN 'B';
    ELSIF p_avg >= 60 THEN RETURN 'C';
    ELSIF p_avg >= 50 THEN RETURN 'D';
    ELSIF p_avg >= 40 THEN RETURN 'E';
    ELSE RETURN 'F';
    END IF;
END;
/
