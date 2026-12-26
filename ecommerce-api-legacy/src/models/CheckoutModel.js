const { PaymentDeniedError } = require('../errors');
const { PAYMENT_STATUS, authorizeCard } = require('./PaymentModel');

class CheckoutModel {
    constructor(database, { users, enrollments, payments, auditLogs }) {
        this.database = database;
        this.users = users;
        this.enrollments = enrollments;
        this.payments = payments;
        this.auditLogs = auditLogs;
    }

    async purchase({ course, buyer, cardNumber }) {
        const status = authorizeCard(cardNumber);
        if (status === PAYMENT_STATUS.DENIED) throw new PaymentDeniedError('Pagamento recusado');

        return this.database.transaction(async (tx) => {
            const userId = await this.users.findOrCreate(buyer, tx);
            const enrollmentId = await this.enrollments.create({ userId, courseId: course.id }, tx);
            await this.payments.create({ enrollmentId, amount: course.price, status }, tx);
            await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`, tx);
            return enrollmentId;
        });
    }
}

module.exports = CheckoutModel;
