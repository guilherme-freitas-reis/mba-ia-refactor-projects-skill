const { Router } = require('express');
const asyncHandler = require('./asyncHandler');

function userRoutes(controller) {
    const router = Router();

    router.delete('/api/users/:id', asyncHandler(async (req, res) => {
        await controller.deleteUser(req.params.id);
        res.send('Usuário deletado');
    }));

    return router;
}

module.exports = userRoutes;
