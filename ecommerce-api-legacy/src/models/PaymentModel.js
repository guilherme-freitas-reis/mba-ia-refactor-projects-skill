const { ValidationError } = require('../errors');

const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });
const APPROVED_CARD_PREFIX = '4';

function authorizeCard(cardNumber) {
    if (typeof cardNumber !== 'string') throw new ValidationError('Bad Request');
    return cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
}

class PaymentModel {
    async create({ enrollmentId, amount, status }, tx) {
        await tx.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]);
    }
}

module.exports = { PaymentModel, PAYMENT_STATUS, authorizeCard };
