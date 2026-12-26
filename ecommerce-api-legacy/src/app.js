const express = require('express');
const sqlite3 = require('sqlite3');
const { loadConfig } = require('./config');
const { createLogger } = require('./config/logger');
const Database = require('./models/Database');
const { initializeDatabase } = require('./models/schema');
const UserModel = require('./models/UserModel');
const CourseModel = require('./models/CourseModel');
const EnrollmentModel = require('./models/EnrollmentModel');
const { PaymentModel } = require('./models/PaymentModel');
const AuditLogModel = require('./models/AuditLogModel');
const CheckoutModel = require('./models/CheckoutModel');
const FinancialReportModel = require('./models/FinancialReportModel');
const CheckoutController = require('./controllers/CheckoutController');
const ReportController = require('./controllers/ReportController');
const UserController = require('./controllers/UserController');
const checkoutRoutes = require('./views/checkoutRoutes');
const reportRoutes = require('./views/reportRoutes');
const userRoutes = require('./views/userRoutes');
const createAdminAuth = require('./middlewares/adminAuth');
const createErrorHandler = require('./middlewares/errorHandler');

async function start() {
    const config = loadConfig();
    const logger = createLogger(config.logLevel);
    const database = new Database(new sqlite3.Database(config.databasePath));

    const courses = new CourseModel(database);
    const enrollments = new EnrollmentModel();
    const payments = new PaymentModel();
    const auditLogs = new AuditLogModel();
    const users = new UserModel(database, enrollments);
    const checkouts = new CheckoutModel(database, { users, enrollments, payments, auditLogs });
    const financialReports = new FinancialReportModel(database);

    await initializeDatabase(database, { users, courses, enrollments, payments });

    const app = express();
    app.use(express.json());
    app.use(checkoutRoutes(new CheckoutController({ courses, checkouts })));
    app.use(reportRoutes(new ReportController(financialReports), createAdminAuth(config.adminToken)));
    app.use(userRoutes(new UserController(users)));
    app.use(createErrorHandler(logger));

    app.listen(config.port, config.host, () => {
        logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
        if (!config.adminToken) logger.warn('ADMIN_TOKEN não definido: o relatório financeiro recusa todas as requisições');
    });
}

start().catch((error) => {
    console.error('Falha ao iniciar a aplicação', error);
    process.exitCode = 1;
});
