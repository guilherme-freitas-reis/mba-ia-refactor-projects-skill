class DomainError extends Error {}

class ValidationError extends DomainError {}

class PaymentDeniedError extends DomainError {}

class NotFoundError extends DomainError {}

class AccessDeniedError extends DomainError {}

module.exports = { DomainError, ValidationError, PaymentDeniedError, NotFoundError, AccessDeniedError };
