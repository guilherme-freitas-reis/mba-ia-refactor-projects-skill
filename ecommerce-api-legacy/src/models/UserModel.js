const { ValidationError } = require('../errors');
const { hashPassword, generatePassword } = require('./password');

class UserModel {
    constructor(database, enrollments) {
        this.database = database;
        this.enrollments = enrollments;
    }

    findByEmail(email, tx) {
        return tx.get('SELECT id FROM users WHERE email = ?', [email]);
    }

    async create({ name, email, password }, tx) {
        if (password && typeof password !== 'string') throw new ValidationError('Bad Request');

        const passwordHash = await hashPassword(password || generatePassword());
        const { lastID } = await tx.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
        return lastID;
    }

    async findOrCreate(user, tx) {
        const existing = await this.findByEmail(user.email, tx);
        return existing ? existing.id : this.create(user, tx);
    }

    remove(userId) {
        return this.database.transaction(async (tx) => {
            await this.enrollments.unlinkUser(userId, tx);
            await tx.run('DELETE FROM users WHERE id = ?', [userId]);
        });
    }
}

module.exports = UserModel;
