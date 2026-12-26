class EnrollmentModel {
    async create({ userId, courseId }, tx) {
        const { lastID } = await tx.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
        return lastID;
    }

    async unlinkUser(userId, tx) {
        await tx.run('UPDATE enrollments SET user_id = NULL WHERE user_id = ?', [userId]);
    }
}

module.exports = EnrollmentModel;
