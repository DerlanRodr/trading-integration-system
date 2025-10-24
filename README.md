# Trading Integration System

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Overview

Automated system for integrating trading platforms with Google Sheets. This project uses Selenium WebDriver for web scraping and the gspread library for Google Sheets API integration, enabling automated data extraction and real-time updates.

## Features

- 🔐 **Secure Authentication**: Login automation with credential management via environment variables
- 📊 **Data Extraction**: Automated extraction of account balances and profit/loss data
- 📈 **Google Sheets Integration**: Real-time updates to Google Spreadsheets
- 📝 **Comprehensive Logging**: Detailed execution logs for monitoring and debugging
- ⏰ **Scheduled Execution**: Runs in a loop with configurable intervals
- 🌐 **Headless Operation**: Runs without GUI for server deployment

## Tech Stack

- **Python 3.8+**
- **Selenium WebDriver** - Web automation and scraping
- **gspread** - Google Sheets API wrapper
- **python-dotenv** - Environment variable management
- **Google OAuth2** - Secure authentication with Google APIs

## Prerequisites

- Python 3.8 or higher
- Microsoft Edge WebDriver (or adapt for Chrome/Firefox)
- Google Cloud Project with Sheets API enabled
- Service Account credentials (JSON file)

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/DerlanRodr/trading-integration-system.git
cd trading-integration-system
```

2. **Install dependencies**
```bash
pip install selenium gspread python-dotenv google-auth
```

3. **Download WebDriver**
- Download the appropriate WebDriver for your browser
- Place it in your project directory
- Update `PATH_TO_DRIVER` in the script

4. **Set up Google Sheets API**
- Create a project in Google Cloud Console
- Enable Google Sheets API and Google Drive API
- Create a Service Account and download credentials.json
- Place credentials.json in the project root

5. **Configure environment variables**
Create a `.env` file:
```env
EMAIL=your_email@example.com
PASSWORD=your_password
```

6. **Update configuration**
Edit the configuration section in `trading_integration_server.py`:
```python
SPREADSHEET_NAME = "your_spreadsheet_name"
WORKSHEET_NAME = "your_worksheet_name"
CELL_BALANCE = "A1"
CELL_PROFIT = "B1"
LOGIN_URL = "https://your-platform.com/login"
```

## Usage

```bash
python trading_integration_server.py
```

The script will:
1. Connect to your Google Spreadsheet
2. Initialize the WebDriver
3. Log into the trading platform
4. Extract account data
5. Update the spreadsheet
6. Wait 1 hour and repeat

## Project Structure

```
trading-integration-system/
│
├── trading_integration_server.py    # Main script
├── credentials.json                 # Google API credentials (not in repo)
├── .env                            # Environment variables (not in repo)
├── logs/                           # Execution logs directory
├── .gitignore                      # Git ignore file
├── LICENSE                         # MIT License
└── README.md                       # This file
```

## Configuration

All sensitive information should be stored in `.env` and `credentials.json` files, which are excluded from version control.

### XPath Selectors

You'll need to update the XPath selectors in the code to match your specific trading platform:
- Login form elements
- Balance display elements
- Profit/loss elements

Use browser developer tools to inspect and identify the correct selectors.

## Logging

Logs are stored in the `logs/` directory with detailed timestamps and error messages for troubleshooting.

## Security Notes

⚠️ **Important Security Practices:**
- Never commit `.env` or `credentials.json` files
- Use service accounts with minimal required permissions
- Rotate credentials regularly
- Run the script in secure environments only

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This tool is for educational and personal use. Ensure compliance with your trading platform's terms of service. The author is not responsible for any misuse or violations.

## Author

Derlan Rodrigues

---

**Note**: This is a demonstration project with sanitized code. Adapt the selectors and configurations to your specific use case.
