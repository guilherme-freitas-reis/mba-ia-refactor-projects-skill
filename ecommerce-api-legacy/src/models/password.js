const { randomBytes, scrypt } = require('node:crypto');
const { promisify } = require('node:util');

const SALT_BYTES = 16;
const KEY_BYTES = 64;
const RANDOM_PASSWORD_BYTES = 32;

const deriveKey = promisify(scrypt);

async function hashPassword(password) {
    const salt = randomBytes(SALT_BYTES).toString('hex');
    const key = await deriveKey(password, salt, KEY_BYTES);
    return `${salt}:${key.toString('hex')}`;
}

function generatePassword() {
    return randomBytes(RANDOM_PASSWORD_BYTES).toString('hex');
}

module.exports = { hashPassword, generatePassword };
