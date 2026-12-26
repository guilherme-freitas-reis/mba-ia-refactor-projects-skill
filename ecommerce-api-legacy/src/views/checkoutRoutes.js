const { Router } = require('express');
const asyncHandler = require('./asyncHandler');

function checkoutRoutes(controller) {
    const router = Router();

    router.post('/api/checkout', asyncHandler(async (req, res) => {
        const { usr, eml, pwd, c_id: courseId, card } = req.body;
        const enrollmentId = await controller.checkout({ name: usr, email: eml, password: pwd, courseId, cardNumber: card });
        res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    }));

    return router;
}

module.exports = checkoutRoutes;
