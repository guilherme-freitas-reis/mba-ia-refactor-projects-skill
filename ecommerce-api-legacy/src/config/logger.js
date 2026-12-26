const LEVELS = ['error', 'warn', 'info'];

function createLogger(level) {
    const threshold = LEVELS.indexOf(level);
    if (threshold === -1) {
        throw new Error(`LOG_LEVEL inválido: ${level}. Use ${LEVELS.join(', ')}`);
    }

    const write = (name) => (message, ...details) => {
        if (LEVELS.indexOf(name) > threshold) return;
        console[name](`${new Date().toISOString()} [${name.toUpperCase()}] ${message}`, ...details);
    };

    return { error: write('error'), warn: write('warn'), info: write('info') };
}

module.exports = { createLogger };
