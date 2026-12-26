const { existsSync } = require('node:fs');

const ENV_FILE = '.env';
const DEFAULT_PORT = 3000;
const DEFAULT_DATABASE_PATH = ':memory:';
const DEFAULT_LOG_LEVEL = 'info';
const MAX_PORT = 65535;

function parsePort(value) {
    if (!value) return DEFAULT_PORT;
    const port = Number(value);
    if (!Number.isInteger(port) || port < 0 || port > MAX_PORT) {
        throw new Error(`PORT inválida: ${value}`);
    }
    return port;
}

function loadConfig() {
    if (existsSync(ENV_FILE)) process.loadEnvFile(ENV_FILE);

    return Object.freeze({
        port: parsePort(process.env.PORT),
        host: process.env.HOST || undefined,
        databasePath: process.env.DATABASE_PATH || DEFAULT_DATABASE_PATH,
        adminToken: process.env.ADMIN_TOKEN || '',
        logLevel: process.env.LOG_LEVEL || DEFAULT_LOG_LEVEL
    });
}

module.exports = { loadConfig };
