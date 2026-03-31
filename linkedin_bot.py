import time
import os
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def setup_driver():
    """Sets up and returns a Chrome WebDriver."""
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless') # Uncomment to run in the background
    options.add_argument('--disable-notifications')
    options.add_argument('--start-maximized')

    # We use webdriver-manager to automatically handle the chromedriver binary
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def login_to_linkedin(driver, email, password):
    """Logs into LinkedIn using the provided credentials."""
    logging.info("Navigating to LinkedIn login page...")
    driver.get("https://www.linkedin.com/login")

    try:
        # Wait for the email field to be present
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        password_field = driver.find_element(By.ID, "password")

        logging.info("Entering credentials...")
        email_field.send_keys(email)
        password_field.send_keys(password)

        # Submit the form
        password_field.send_keys(Keys.RETURN)

        # Wait until we're redirected to the feed or a security check appears
        # Note: LinkedIn often requires 2FA or CAPTCHA, which requires manual intervention.
        try:
            WebDriverWait(driver, 15).until(
                EC.url_contains("feed")
            )
            logging.info("Successfully logged in.")
            return True
        except Exception:
            logging.warning("Login took too long or requires manual verification (2FA/CAPTCHA). Please check the browser.")
            # Give the user some time to manually pass the security check if running non-headless
            time.sleep(30)
            if "feed" in driver.current_url or "checkpoint" not in driver.current_url:
                 logging.info("Seems to have passed the check.")
                 return True
            return False

    except Exception as e:
        logging.error(f"Failed to log in: {e}")
        return False

def process_applicants(driver, applicants_url, message_template):
    """
    Navigates to the applicants page, iterates through them, marks them as a good fit,
    and sends a personalized message.
    """
    logging.info(f"Navigating to applicants URL: {applicants_url}")
    driver.get(applicants_url)

    # Wait for the page to load
    time.sleep(5)

    try:
        # NOTE: The selectors here are highly dependent on the current LinkedIn UI and your specific account type (Recruiter, Recruiter Lite, or standard Jobs).
        # You will likely need to inspect the page and update these selectors.

        # Example: Find all applicant cards in the list
        # This is a generic placeholder selector. You should replace it with the actual class or attribute.
        applicant_cards_selector = "li.job-application-card, div.applicant-container"

        applicant_elements = driver.find_elements(By.CSS_SELECTOR, applicant_cards_selector)
        logging.info(f"Found {len(applicant_elements)} applicants on this page.")

        for index in range(len(applicant_elements)):
            # Re-fetch elements to avoid stale element references if the DOM changes
            applicants = driver.find_elements(By.CSS_SELECTOR, applicant_cards_selector)
            if index >= len(applicants):
                break

            applicant = applicants[index]

            try:
                # 1. Click on the applicant to open their profile/details
                logging.info(f"Processing applicant {index + 1}...")
                applicant.click()
                time.sleep(3) # Wait for details to load

                # Extract applicant's name (for personalization)
                # Placeholder selector for name
                applicant_name = "Aday"
                try:
                    name_elements = driver.find_elements(By.CSS_SELECTOR, "h2.applicant-name, span.profile-name")
                    if name_elements:
                        applicant_name = name_elements[0].text.split(" ")[0]
                except Exception as e:
                    logging.warning(f"Could not find name element, defaulting to 'Aday': {e}")

                # 2. Mark as "Good fit"
                # Placeholder selector for the "Good fit" button
                try:
                    good_fit_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Uygun') or contains(text(), 'Good fit')]")
                    good_fit_button.click()
                    logging.info(f"Marked {applicant_name} as 'Uygun/Good fit'.")
                    time.sleep(2)
                except Exception as e:
                    logging.warning(f"Could not find or click 'Good fit' button for {applicant_name}: {e}")

                # 3. Send a message
                # Placeholder selector for the message button
                try:
                    message_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Mesaj') or contains(text(), 'Message')]")
                    message_button.click()
                    time.sleep(2)

                    # Locate the message text area
                    message_box = driver.find_element(By.CSS_SELECTOR, "textarea.msg-form__contenteditable")

                    # Personalize the message
                    personalized_message = message_template.replace("{name}", applicant_name)

                    # Clear and type the message
                    message_box.clear()
                    message_box.send_keys(personalized_message)
                    time.sleep(1)

                    # Send the message
                    send_button = driver.find_element(By.XPATH, "//button[contains(@class, 'msg-form__send-button')]")
                    send_button.click()
                    logging.info(f"Sent message to {applicant_name}.")
                    time.sleep(2)

                    # Close the message box if it stays open
                    close_msg_button = driver.find_elements(By.XPATH, "//button[contains(@class, 'msg-overlay-bubble-header__control--close-btn')]")
                    if close_msg_button:
                        close_msg_button[0].click()
                        time.sleep(1)

                except Exception as e:
                    logging.warning(f"Could not send message to {applicant_name}: {e}")

            except Exception as e:
                 logging.error(f"Error processing applicant {index + 1}: {e}")

            # Add a delay to avoid rate limiting or looking like a bot
            time.sleep(5)

    except Exception as e:
        logging.error(f"Error while processing applicants: {e}")

if __name__ == "__main__":
    load_dotenv()
    LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
    LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")

    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        logging.error("Please set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in your .env file.")
        exit(1)

    # Set the URL of your job applicants page
    # Example: https://www.linkedin.com/my-items/posted-jobs/?jobId=123456
    APPLICANTS_URL = os.getenv("LINKEDIN_APPLICANTS_URL")

    if not APPLICANTS_URL:
         logging.error("Please set LINKEDIN_APPLICANTS_URL in your .env file.")
         exit(1)

    # Define the personalized message template. Use {name} as a placeholder.
    MESSAGE_TEMPLATE = """Merhaba {name},

Başvurunuz için teşekkür ederiz. Profilinizi inceledik ve pozisyonumuz için uygun bulduk.
En kısa sürede sizinle iletişime geçeceğiz.

İyi günler,
[Şirketiniz/Adınız]
"""

    driver = setup_driver()
    try:
        success = login_to_linkedin(driver, LINKEDIN_EMAIL, LINKEDIN_PASSWORD)
        if success:
            logging.info("Login process completed.")
            process_applicants(driver, APPLICANTS_URL, MESSAGE_TEMPLATE)
    finally:
        time.sleep(5)
        driver.quit()
