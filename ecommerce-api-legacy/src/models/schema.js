const { PAYMENT_STATUS } = require('./PaymentModel');

const TABLES = [
    'CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT)',
    'CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)',
    'CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)',
    'CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER UNIQUE, amount REAL, status TEXT)',
    'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)'
];

const SEED_USER = { name: 'Leonan', email: 'leonan@fullcycle.com.br', password: '123' };
const SEED_COURSES = [
    { title: 'Clean Architecture', price: 997.00 },
    { title: 'Docker', price: 497.00 }
];

function initializeDatabase(database, { users, courses, enrollments, payments }) {
    return database.transaction(async (tx) => {
        for (const table of TABLES) await tx.run(table);
        if (await courses.hasAny(tx)) return;

        const userId = await users.create(SEED_USER, tx);
        const courseIds = [];
        for (const course of SEED_COURSES) courseIds.push(await courses.create(course, tx));

        const enrollmentId = await enrollments.create({ userId, courseId: courseIds[0] }, tx);
        await payments.create({ enrollmentId, amount: SEED_COURSES[0].price, status: PAYMENT_STATUS.PAID }, tx);
    });
}

module.exports = { initializeDatabase };
