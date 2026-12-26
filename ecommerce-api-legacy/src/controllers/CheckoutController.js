const { NotFoundError, ValidationError } = require('../errors');

class CheckoutController {
    constructor({ courses, checkouts }) {
        this.courses = courses;
        this.checkouts = checkouts;
    }

    async checkout({ name, email, password, courseId, cardNumber }) {
        if (!name || !email || !courseId || !cardNumber) throw new ValidationError('Bad Request');

        const course = await this.courses.findActiveById(courseId);
        if (!course) throw new NotFoundError('Curso não encontrado');

        return this.checkouts.purchase({ course, buyer: { name, email, password }, cardNumber });
    }
}

module.exports = CheckoutController;
