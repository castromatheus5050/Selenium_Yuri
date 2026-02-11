# driver_manager.py
import os
import pickle
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

class DriverManager:
    def __init__(self, cookies_dir="cookies"):
        """
        Initialize the DriverManager with Chrome driver and cookies directory
        """
        self.cookies_dir = cookies_dir
        self.driver = None
        
        # Create cookies directory if it doesn't exist
        if not os.path.exists(self.cookies_dir):
            os.makedirs(self.cookies_dir)
    
    def setup_driver(self):
        """
        Setup Chrome driver with visible browsing
        """
        print("Setting up Chrome driver...")
        
        # Configure Chrome options for visible browsing
        chrome_options = Options()
        
        # Add some common options to make browsing more stable
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Disable notifications
        chrome_options.add_argument("--disable-notifications")
        
        # Keep browser open
        chrome_options.add_experimental_option("detach", True)
        
        # Initialize driver
        self.driver = webdriver.Chrome(options=chrome_options)
        
        # Set window size
        self.driver.set_window_size(1200, 800)
        
        print("Chrome driver setup complete.")
        return self.driver
    
    def wait_for_matrix_table(self, timeout=30):
        """
        Wait for the matrix table to be present on the page
        This confirms successful authentication
        """
        print("Waiting for matrix table to confirm authentication...")
        
        try:
            # Wait for the range table to be present
            wait = WebDriverWait(self.driver, timeout)
            matrix_table = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '.ra_table.ra_table-container'))
            )
            
            # Also wait for it to be visible
            wait.until(EC.visibility_of(matrix_table))
            
            print("✓ Matrix table found. Authentication confirmed.")
            return True
        except Exception as e:
            print(f"✗ Error waiting for matrix table: {e}")
            return False
    
    def save_cookies(self, domain="gtowizard.com"):
        """
        Save cookies to a file for the specified domain
        """
        if not self.driver:
            print("No driver instance available.")
            return False
        
        try:
            # Get cookies from the driver
            cookies = self.driver.get_cookies()
            
            # Save cookies to file
            cookie_file = os.path.join(self.cookies_dir, f"{domain}_cookies.pkl")
            
            with open(cookie_file, 'wb') as file:
                pickle.dump(cookies, file)
            
            print(f"✓ Cookies saved to: {cookie_file}")
            return True
        except Exception as e:
            print(f"✗ Error saving cookies: {e}")
            return False
    
    def load_cookies(self, domain="gtowizard.com"):
        """
        Load cookies from file and add them to the driver
        """
        if not self.driver:
            print("No driver instance available.")
            return False
        
        try:
            # Load cookies from file
            cookie_file = os.path.join(self.cookies_dir, f"{domain}_cookies.pkl")
            
            if not os.path.exists(cookie_file):
                print(f"✗ Cookie file not found: {cookie_file}")
                return False
            
            with open(cookie_file, 'rb') as file:
                cookies = pickle.load(file)
            
            # Add each cookie to the driver
            for cookie in cookies:
                self.driver.add_cookie(cookie)
            
            print(f"✓ Cookies loaded from: {cookie_file}")
            return True
        except Exception as e:
            print(f"✗ Error loading cookies: {e}")
            return False
    
    def manual_login(self, auth_url, max_wait_time=300):
        """
        Perform manual login by navigating to URL and waiting for user to login
        """
        print(f"\n{'='*60}")
        print("MANUAL LOGIN PROCESS")
        print("="*60)
        print(f"Navigating to authentication URL: {auth_url}")
        print("\nPlease follow these steps:")
        print("1. The browser will open and navigate to the authentication page")
        print("2. Login manually using your Google account")
        print("3. After login, the browser will automatically proceed")
        print("4. If successful, cookies will be saved for future use")
        print("\nWaiting for manual login...")
        
        # Navigate to the authentication URL
        self.driver.get(auth_url)
        
        # Wait for user to manually login
        print(f"You have {max_wait_time//60} minutes to complete the login...")
        
        try:
            # Wait for matrix table to appear (confirms successful authentication)
            if self.wait_for_matrix_table(timeout=max_wait_time):
                # Save cookies after successful login
                self.save_cookies()
                print("✓ Manual login completed successfully!")
                return True
            else:
                print("✗ Authentication confirmation failed.")
                return False
        except Exception as e:
            print(f"✗ Error during manual login: {e}")
            return False
    
    def auto_login(self, url):
        """
        Attempt to auto-login using saved cookies
        """
        print(f"\nAttempting auto-login for: {url}")
        
        # First navigate to the domain (cookies need to be set on the domain)
        self.driver.get("https://app.gtowizard.com/")
        time.sleep(2)  # Wait for page to load
        
        # Load saved cookies
        if not self.load_cookies():
            print("✗ Auto-login failed: Could not load cookies")
            return False
        
        # Refresh to apply cookies
        self.driver.refresh()
        time.sleep(2)
        
        # Now navigate to the target URL
        self.driver.get(url)
        
        # Wait a moment for page to load with cookies
        time.sleep(3)
        
        # Check if we're authenticated by looking for the matrix table
        if self.wait_for_matrix_table(timeout=10):
            print("✓ Auto-login successful!")
            return True
        else:
            print("✗ Auto-login failed: Could not find matrix table")
            return False
    
    def close(self):
        """
        Close the driver
        """
        if self.driver:
            print("Closing browser...")
            self.driver.quit()
            self.driver = None