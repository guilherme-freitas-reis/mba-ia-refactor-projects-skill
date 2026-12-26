const { promisify } = require('node:util');

function createExecutor(connection) {
    return {
        get: promisify(connection.get.bind(connection)),
        all: promisify(connection.all.bind(connection)),
        run: (sql, params = []) => new Promise((resolve, reject) => {
            connection.run(sql, params, function (error) {
                if (error) reject(error);
                else resolve({ lastID: this.lastID, changes: this.changes });
            });
        })
    };
}

class Database {
    constructor(connection) {
        this.executor = createExecutor(connection);
        this.queue = Promise.resolve();
    }

    get(sql, params = []) {
        return this.enqueue(() => this.executor.get(sql, params));
    }

    all(sql, params = []) {
        return this.enqueue(() => this.executor.all(sql, params));
    }

    transaction(work) {
        return this.enqueue(async () => {
            await this.executor.run('BEGIN IMMEDIATE');
            try {
                const result = await work(this.executor);
                await this.executor.run('COMMIT');
                return result;
            } catch (error) {
                await this.executor.run('ROLLBACK');
                throw error;
            }
        });
    }

    enqueue(task) {
        const result = this.queue.then(task);
        this.queue = result.catch(() => {});
        return result;
    }
}

module.exports = Database;
