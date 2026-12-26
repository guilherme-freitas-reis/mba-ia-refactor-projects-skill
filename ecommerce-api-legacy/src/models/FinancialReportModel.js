const { PAYMENT_STATUS } = require('./PaymentModel');

const UNKNOWN_STUDENT = 'Unknown';

const REPORT_QUERY = `
    SELECT c.id AS courseId, c.title, e.id AS enrollmentId, u.name AS studentName, p.amount, p.status
    FROM courses c
    LEFT JOIN enrollments e ON e.course_id = c.id
    LEFT JOIN users u ON u.id = e.user_id
    LEFT JOIN payments p ON p.enrollment_id = e.id
    ORDER BY c.id, e.id
`;

function summarizeByCourse(rows) {
    const courses = new Map();

    for (const row of rows) {
        if (!courses.has(row.courseId)) {
            courses.set(row.courseId, { title: row.title, revenue: 0, students: [] });
        }
        if (row.enrollmentId === null) continue;

        const course = courses.get(row.courseId);
        if (row.status === PAYMENT_STATUS.PAID) course.revenue += row.amount;
        course.students.push({ name: row.studentName ?? UNKNOWN_STUDENT, paidAmount: row.amount ?? 0 });
    }

    return [...courses.values()];
}

class FinancialReportModel {
    constructor(database) {
        this.database = database;
    }

    async generate() {
        return summarizeByCourse(await this.database.all(REPORT_QUERY));
    }
}

module.exports = FinancialReportModel;
