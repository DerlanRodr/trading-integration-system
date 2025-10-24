"""Trading Platform Integration System

Automated system for extracting data from trading platforms and updating Google Sheets.
Uses Selenium WebDriver for web scraping and gspread for Google Sheets integration.
"""

import os
import time
import logging
from dotenv import load_dotenv
import gspread
from google.oauth2.service_account import Credentials

# Selenium imports
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException

# --- CONFIGURATION SECTION ---
# Update these values according to your needs
SPREADSHEET_NAME = "your_spreadsheet_name"  # Name of your Google Spreadsheet
WORKSHEET_NAME = "your_worksheet_name"  # Name of the worksheet/tab

# Cell references to update (use A1 notation)
CELL_BALANCE = "A1"  # Cell for account balance
CELL_PROFIT = "B1"  # Cell for current profit

# WebDriver configuration
PATH_TO_DRIVER = "path/to/your/driver"  # Path to your WebDriver (e.g., msedgedriver.exe)
LOGIN_URL = "https://example.com/login"  # Login URL of your trading platform

# -----------------------------------

# --- DYNAMIC PATH LOGIC ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- LOGGING CONFIGURATION ---
log_directory = os.path.join(BASE_DIR, "logs")
if not os.path.exists(log_directory):
    os.makedirs(log_directory)

log_file = os.path.join(log_directory, "execution_log.txt")
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

console = logging.StreamHandler()
console.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
console.setFormatter(formatter)
logging.getLogger("").addHandler(console)

# Load environment variables from .env file
load_dotenv()
EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")

if not EMAIL or not PASSWORD:
    logging.error("Credentials (EMAIL or PASSWORD) not loaded from .env file.")
    exit()


def setup_driver():
    """Configure and return the WebDriver."""
    try:
        service = Service(executable_path=PATH_TO_DRIVER)
        options = webdriver.EdgeOptions()
        options.add_argument("--headless")  # Run in headless mode
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        driver = webdriver.Edge(service=service, options=options)
        logging.info("WebDriver configured successfully.")
        return driver
    except Exception as e:
        logging.error(f"Error configuring WebDriver: {e}")
        return None


def login(driver, email, password):
    """Perform login on the trading platform."""
    try:
        driver.get(LOGIN_URL)
        logging.info(f"Accessing URL: {LOGIN_URL}")

        # Wait for email field and enter credentials
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "email_field_id"))
        )
        email_field.send_keys(email)
        logging.info("Email entered.")

        password_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "password_field_id"))
        )
        password_field.send_keys(password)
        logging.info("Password entered.")

        login_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
        )
        login_button.click()
        logging.info("Login button clicked.")

        time.sleep(5)
        logging.info("Post-login page loaded.")

        if "account" in driver.current_url:
            logging.info("Login successful.")
            return True
        else:
            logging.warning(f"Login may have failed. Current URL: {driver.current_url}")
            return False

    except TimeoutException:
        logging.error("Timeout while trying to find login elements.")
        return False
    except Exception as e:
        logging.error(f"Unexpected error during login: {e}")
        return False


def connect_spreadsheet():
    """Connect to Google Spreadsheet using credentials."""
    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        credentials_path = os.path.join(BASE_DIR, 'credentials.json')
        creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
        client = gspread.authorize(creds)
        sheet = client.open(SPREADSHEET_NAME).worksheet(WORKSHEET_NAME)
        logging.info(f"Connected to spreadsheet '{SPREADSHEET_NAME}'.")
        return sheet
    except FileNotFoundError:
        logging.error("credentials.json file not found.")
        return None
    except Exception as e:
        logging.error(f"Error connecting to spreadsheet: {e}")
        return None


def format_spreadsheet_cells(sheet):
    """Apply initial formatting to spreadsheet cells."""
    if sheet is None:
        logging.warning("Cannot format cells - sheet not connected.")
        return

    try:
        sheet.format(CELL_BALANCE, {
            "numberFormat": {
                "type": "CURRENCY",
                "pattern": "$#,##0.00"
            },
            "horizontalAlignment": "RIGHT"
        })
        sheet.format(CELL_PROFIT, {
            "numberFormat": {
                "type": "CURRENCY",
                "pattern": "$#,##0.00"
            },
            "horizontalAlignment": "RIGHT"
        })
        logging.info("Cell formatting applied.")
    except Exception as e:
        logging.error(f"Error applying formatting: {e}")


def get_account_balance(driver):
    """Extract account balance from trading platform."""
    if driver is None:
        logging.error("WebDriver not provided.")
        return 0.0

    try:
        logging.info("Navigating to account page...")
        driver.get("https://example.com/account")
        time.sleep(3)

        try:
            balance_element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@class='balance']"))
            )
            balance_str = balance_element.text.replace("$", "").replace(",", ".")
            balance = float(balance_str)
            logging.info(f"Account balance extracted: {balance}")
            return balance
        except (TimeoutException, NoSuchElementException):
            logging.error("Balance element not found.")
            return 0.0
        except ValueError:
            logging.error(f"Could not convert '{balance_str}' to float.")
            return 0.0
    except Exception as e:
        logging.error(f"Error getting account balance: {e}")
        return 0.0


def get_account_profit(driver):
    """Extract profit/loss from trading platform."""
    if driver is None:
        logging.error("WebDriver not provided.")
        return 0.0

    try:
        logging.info("Extracting profit data...")
        try:
            profit_element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@class='profit']"))
            )
            profit_str = profit_element.text.replace("$", "").replace(",", ".")
            profit = float(profit_str)
            logging.info(f"Profit extracted: {profit}")
            return profit
        except (TimeoutException, NoSuchElementException):
            logging.error("Profit element not found.")
            return 0.0
        except ValueError:
            logging.error(f"Could not convert '{profit_str}' to float.")
            return 0.0
    except Exception as e:
        logging.error(f"Error getting profit: {e}")
        return 0.0


# --- MAIN LOOP ---
if __name__ == "__main__":
    logging.info("Starting Trading Integration System...")
    
    # Connect to spreadsheet
    spreadsheet = connect_spreadsheet()
    
    if spreadsheet is not None:
        format_spreadsheet_cells(spreadsheet)
    else:
        logging.warning("Could not connect to spreadsheet. Continuing without integration.")
    
    # Main execution loop - runs every hour
    while True:
        driver = None
        try:
            # Setup WebDriver
            driver = setup_driver()
            if driver is None:
                logging.error("Could not start WebDriver. Skipping cycle.")
                time.sleep(3600)  # Wait 1 hour
                continue
            
            # Login to platform
            if not login(driver, EMAIL, PASSWORD):
                logging.error("Login failed. Skipping cycle.")
                time.sleep(3600)
                continue
            
            # Extract data from platform
            account_balance = get_account_balance(driver)
            account_profit = get_account_profit(driver)
            
            # Update spreadsheet if connected
            if spreadsheet is not None:
                spreadsheet.update(range_name=CELL_BALANCE, values=[[account_balance]])
                logging.info(f"Balance updated: ${account_balance:.2f}")
                
                spreadsheet.update(range_name=CELL_PROFIT, values=[[account_profit]])
                logging.info(f"Profit updated: ${account_profit:.2f}")
            else:
                logging.warning("Spreadsheet not connected - data not saved.")
            
            logging.info("Cycle completed successfully.")
            
        except Exception as e:
            logging.error(f"Error in main process: {e}")
        
        finally:
            if driver:
                driver.quit()
                logging.info("WebDriver closed.")
            
            logging.info("Waiting 1 hour for next cycle...")
            time.sleep(3600)  # Wait 1 hour (3600 seconds)
