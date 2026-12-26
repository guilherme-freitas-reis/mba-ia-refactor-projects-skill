const { createHash, timingSafeEqual } = require('node:crypto');
const { AccessDeniedError } = require('../errors');

const ADMIN_TOKEN_HEADER = 'X-Admin-Token';

const digest = (value) => createHash('sha256').update(value).digest();

function createAdminAuth(adminToken) {
    return (req, res, next) => {
        const receivedToken = req.get(ADMIN_TOKEN_HEADER) || '';
        const isAdmin = Boolean(adminToken) && timingSafeEqual(digest(receivedToken), digest(adminToken));
        next(isAdmin ? undefined : new AccessDeniedError('Acesso negado'));
    };
}

module.exports = createAdminAuth;
