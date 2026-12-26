class UserController {
    constructor(users) {
        this.users = users;
    }

    deleteUser(userId) {
        return this.users.remove(userId);
    }
}

module.exports = UserController;
