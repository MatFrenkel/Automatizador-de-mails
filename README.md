# AutoFlow Reports

<div align="center">

**Professional Email Automation System for Processing Attachments and Generating Reports**

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

---

## 📋 Problem Statement

Organizations frequently receive structured data via email attachments (invoices, reports, sales data) that require manual processing, consolidation, and reporting. This repetitive workflow is:

- **Time-consuming**: Manual download and data entry
- **Error-prone**: Human errors in data transfer
- **Inefficient**: Delays in generating management reports
- **Not scalable**: Growing email volume overwhelms manual processes

**AutoFlow Reports** automates this entire workflow end-to-end.

---

## 💡 Solution Overview

AutoFlow Reports is a production-ready email automation system that:

1. **Monitors** email accounts via IMAP (Gmail, Outlook, etc.)
2. **Filters** emails by sender, subject, and date
3. **Downloads** attachments (CSV, Excel, PDF)
4. **Processes** and normalizes data automatically
5. **Generates** formatted Excel and PDF reports
6. **Persists** processing history in SQLite database
7. **Logs** all operations for auditability

### Workflow Diagram

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌─────────────┐
│   Email     │────▶│   Download   │────▶│   Process    │────▶│  Generate   │
│  Monitoring │     │  Attachments │     │  & Normalize │     │   Reports   │
└─────────────┘     └──────────────┘     └──────────────┘     └─────────────┘
      │                     │                     │                    │
      ▼                     ▼                     ▼                    ▼
  IMAP Client         Local Storage         pandas/pdfplumber    Excel + PDF
```

---

## ✨ Key Features

- ✅ **IMAP Email Processing**: Compatible with Gmail, Outlook, and enterprise email servers
- ✅ **Multi-Format Support**: CSV, Excel (.xlsx), and PDF table extraction
- ✅ **Intelligent Data Normalization**: Auto-detect and clean dates, amounts, text
- ✅ **Automated Reporting**: Generate Excel and PDF reports with summaries
- ✅ **Database Persistence**: Track processed emails and results in SQLite
- ✅ **Production-Ready Logging**: Rotating logs with configurable levels
- ✅ **Error Resilience**: Comprehensive error handling prevents crashes
- ✅ **Environment-Based Config**: Secure credential management via `.env`
- ✅ **Scheduled Execution**: Designed for cron/Task Scheduler automation
- ✅ **Comprehensive Tests**: pytest suite with fixtures

---

## 🏗️ Architecture

### Modular Design

```
AutoFlow Reports/
├── Email Reader       → IMAP connection & attachment handling
├── File Processor     → CSV/Excel/PDF parsing & normalization
├── Report Generator   → Excel/PDF export with formatting
├── Storage            → SQLite database & models
├── Configuration      → Settings & logging management
└── Main Orchestrator  → End-to-end workflow coordination
```

### Design Principles

- **Separation of Concerns**: Each module has a single, well-defined responsibility
- **Extensibility**: Easy to add new file types, report formats, or email providers
- **Testability**: Comprehensive test coverage with pytest
- **Security**: No hardcoded credentials, environment-based configuration
- **Observability**: Detailed logging at every step

---

## 🚀 Setup Guide

### Prerequisites

- **Python 3.12+** (recommended) or Python 3.10+
- **Email Account** with IMAP access
  - Gmail: Requires [App Password](https://support.google.com/accounts/answer/185833)
  - Outlook: Standard password or app-specific password

### Installation

1. **Clone or download the project**:
   ```bash
   cd "C:\Users\tigre\OneDrive\Escritorio\proyectos\Automatizador de mails"
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -e .
   
   # Or for development with tests:
   pip install -e ".[dev]"
   ```

### Configuration

1. **Copy environment template**:
   ```bash
   copy .env.example .env
   ```

2. **Edit `.env` file** with your credentials:
   ```env
   # Email Configuration
   EMAIL_HOST=imap.gmail.com
   EMAIL_PORT=993
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   
   # Email Filters (optional)
   EMAIL_SENDER_FILTER=reports@company.com
   EMAIL_SUBJECT_FILTER=Daily Report
   EMAIL_DAYS_BACK=7
   EMAIL_UNREAD_ONLY=true
   
   # Paths (defaults are fine for most cases)
   DOWNLOAD_PATH=./downloads
   REPORTS_PATH=./reports
   LOGS_PATH=./logs
   DATABASE_PATH=./autoflow.db
   
   # Logging
   LOG_LEVEL=INFO
   ```

### Gmail-Specific Setup

1. Enable 2-Factor Authentication on your Google account
2. Generate an [App Password](https://myaccount.google.com/apppasswords)
3. Use the app password in `EMAIL_PASSWORD` (not your regular password)

### Outlook-Specific Setup

1. Use your full email address in `EMAIL_USER`
2. Use your regular password or app-specific password
3. Ensure IMAP is enabled in Outlook settings

---

## 💻 Usage

### Manual Execution

Run the automation workflow:

```bash
python app/main.py
```

Or using the installed command:

```bash
autoflow
```

### Expected Output

```
================================================================================
AutoFlow Reports - Starting
================================================================================
2024-02-04 13:25:00 - INFO - Database initialized: ./autoflow.db
2024-02-04 13:25:01 - INFO - Connecting to email server...
2024-02-04 13:25:02 - INFO - Successfully connected as user@gmail.com
2024-02-04 13:25:03 - INFO - Found 3 emails matching criteria
2024-02-04 13:25:03 - INFO - Found 3 new emails to process
2024-02-04 13:25:04 - INFO - Downloaded attachment: sales_report.xlsx
2024-02-04 13:25:05 - INFO - Successfully processed sales_report.xlsx: 45 records
2024-02-04 13:25:06 - INFO - Excel report generated: ./reports/autoflow_report_20240204_132506.xlsx
2024-02-04 13:25:07 - INFO - PDF report generated: ./reports/autoflow_report_20240204_132507.pdf
================================================================================
AutoFlow Reports - Completed Successfully
================================================================================
```

### Scheduled Execution

#### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at 9:00 AM)
4. Set action:
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `app/main.py`
   - Start in: `C:\Users\tigre\OneDrive\Escritorio\proyectos\Automatizador de mails`

#### Linux/Mac (cron)

```bash
# Edit crontab
crontab -e

# Add job (runs daily at 9:00 AM)
0 9 * * * cd /path/to/autoflow_reports && /path/to/venv/bin/python app/main.py
```

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run with Coverage

```bash
pytest tests/ --cov=app --cov-report=html
```

### Create Test Fixtures

```bash
python tests/conftest.py
```

---

## 📁 Project Structure

```
autoflow_reports/
├── app/                        # Main application code
│   ├── config/                 # Configuration & logging
│   │   ├── settings.py         # Environment variable loader
│   │   └── logger.py           # Logging setup
│   ├── email_reader/           # Email processing
│   │   ├── imap_client.py      # IMAP connection handler
│   │   └── email_processor.py  # Email parsing & attachments
│   ├── file_processor/         # File parsing & normalization
│   │   ├── base_processor.py   # Abstract processor class
│   │   ├── csv_processor.py    # CSV parser
│   │   ├── excel_processor.py  # Excel parser
│   │   ├── pdf_processor.py    # PDF table extractor
│   │   └── data_normalizer.py  # Data cleaning utilities
│   ├── report_generator/       # Report creation
│   │   ├── report_builder.py   # Data aggregation
│   │   ├── excel_exporter.py   # Excel report generation
│   │   └── pdf_exporter.py     # PDF report generation
│   ├── storage/                # Database layer
│   │   ├── database.py         # SQLite connection
│   │   └── models.py           # Data models & CRUD
│   └── main.py                 # Main orchestrator
├── tests/                      # Test suite
│   ├── test_csv_processor.py
│   ├── test_excel_processor.py
│   ├── test_data_normalizer.py
│   ├── test_report_builder.py
│   └── conftest.py             # Test fixtures
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── pyproject.toml              # Project configuration
├── Dockerfile                  # Docker containerization
└── README.md                   # This file
```

---

## 🔍 Technical Highlights (For Recruiters)

### Clean Architecture
- **Modular Design**: Each component has a single responsibility
- **Dependency Injection**: Testable and maintainable
- **Abstract Base Classes**: Extensible processor pattern

### Production-Ready
- **Error Handling**: Try/except blocks with detailed logging
- **Configuration Management**: Environment variables, no hardcoded secrets
- **Database Persistence**: Track processing history for auditability
- **Rotating Logs**: Automatic log rotation to prevent disk fill

### Best Practices
- **Type Hints**: Improved code readability and IDE support
- **Docstrings**: Comprehensive documentation for all functions
- **Testing**: pytest suite with fixtures and coverage
- **Security**: Credentials via environment variables
- **Automation-First**: Designed for scheduled execution

### Enterprise-Grade Features
- **IMAP Compatibility**: Works with Gmail, Outlook, Exchange
- **Multi-Format Support**: CSV, Excel, PDF processing
- **Data Normalization**: Automatic cleaning of dates, amounts, text
- **Formatted Reports**: Professional Excel and PDF output
- **Idempotency**: Prevents duplicate processing of emails

---

## 🔮 Future Enhancements

### Scalability
- [ ] **Cloud Storage**: S3/Azure Blob for attachments
- [ ] **PostgreSQL**: Replace SQLite for multi-user scenarios
- [ ] **Redis Queue**: Asynchronous processing with Celery

### Advanced Features
- [ ] **Machine Learning**: Auto-classification of email content
- [ ] **OCR Support**: Extract text from image-based PDFs
- [ ] **Email Sending**: Auto-reply with generated reports
- [ ] **Web Dashboard**: Real-time monitoring UI
- [ ] **API Endpoints**: REST API for external integrations

### Analytics
- [ ] **Advanced Reporting**: Trends, forecasts, anomaly detection
- [ ] **Data Warehouse**: Integration with BI tools (Tableau, Power BI)
- [ ] **Alert System**: Notifications for processing failures or thresholds

---

## 📄 License

This project is licensed under the MIT License.

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

---

## 📧 Support

For questions or issues:
- Check the logs in `./logs/autoflow.log`
- Review test cases for usage examples
- Verify `.env` configuration

---

## 🌟 Acknowledgments

Built with:
- **pandas** - Data manipulation
- **openpyxl** - Excel generation
- **pdfplumber** - PDF table extraction
- **reportlab** - PDF report generation
- **python-dotenv** - Environment management

---

<div align="center">

**Made with ❤️ for enterprise automation**

[⬆ Back to Top](#autoflow-reports)

</div>
