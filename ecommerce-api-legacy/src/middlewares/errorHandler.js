const { STATUS_CODES } = require('node:http');
const { DomainError, ValidationError, PaymentDeniedError, NotFoundError, AccessDeniedError } = require('../errors');

const STATUS_BY_ERROR = new Map([
    [ValidationError, 400],
    [PaymentDeniedError, 400],
    [AccessDeniedError, 403],
    [NotFoundError, 404]
]);

const isClientError = (status) => status >= 400 && status < 500;

function createErrorHandler(logger) {
    return (error, req, res, next) => {
        if (res.headersSent) return next(error);
        if (error instanceof DomainError) {
            return res.status(STATUS_BY_ERROR.get(error.constructor)).send(error.message);
        }
        if (isClientError(error.status)) {
            return res.status(error.status).send(STATUS_CODES[error.status]);
        }

        logger.error(`Erro inesperado em ${req.method} ${req.path}`, error);
        return res.status(500).send('Erro interno');
    };
}

module.exports = createErrorHandler;
