class ReportController {
    constructor(financialReports) {
        this.financialReports = financialReports;
    }

    getFinancialReport() {
        return this.financialReports.generate();
    }
}

module.exports = ReportController;
