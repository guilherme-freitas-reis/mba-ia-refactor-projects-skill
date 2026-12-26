const { Router } = require('express');
const asyncHandler = require('./asyncHandler');

function serializeCourseReport({ title, revenue, students }) {
    return {
        course: title,
        revenue,
        students: students.map(({ name, paidAmount }) => ({ student: name, paid: paidAmount }))
    };
}

function reportRoutes(controller, requireAdmin) {
    const router = Router();

    router.get('/api/admin/financial-report', requireAdmin, asyncHandler(async (req, res) => {
        const report = await controller.getFinancialReport();
        res.json(report.map(serializeCourseReport));
    }));

    return router;
}

module.exports = reportRoutes;
