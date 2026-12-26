class CourseModel {
    constructor(database) {
        this.database = database;
    }

    findActiveById(courseId) {
        return this.database.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [courseId]);
    }

    async hasAny(tx) {
        return Boolean(await tx.get('SELECT id FROM courses LIMIT 1', []));
    }

    async create({ title, price }, tx) {
        const { lastID } = await tx.run('INSERT INTO courses (title, price, active) VALUES (?, ?, 1)', [title, price]);
        return lastID;
    }
}

module.exports = CourseModel;
