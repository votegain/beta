# LinkedIn Applicant Processing Bot

This is a Python script using Selenium to automate the process of marking LinkedIn job applicants as a "good fit" (Uygun) and sending them a personalized message.

**⚠️ IMPORTANT WARNING:** LinkedIn's Terms of Service strictly prohibit the use of bots and automated scripts. Using this script may result in your LinkedIn account being restricted, temporarily banned, or permanently banned. Use this at your own risk. It is recommended to add realistic delays (`time.sleep()`) and avoid processing hundreds of applications at once to mimic human behavior.

## Prerequisites

1.  Python 3.7 or higher installed on your system.
2.  Google Chrome browser installed.

## Setup

1.  **Clone or download** this repository.
2.  **Install dependencies:** Open a terminal in the project directory and run:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Create a `.env` file:** In the root directory of the project, create a file named `.env` and add your LinkedIn credentials and the URL of your job applicants page.
    ```env
    LINKEDIN_EMAIL=your_email@example.com
    LINKEDIN_PASSWORD=your_password
    LINKEDIN_APPLICANTS_URL=https://www.linkedin.com/my-items/posted-jobs/?jobId=123456...
    ```
4.  **Edit the Message Template:** Open `linkedin_bot.py` and modify the `MESSAGE_TEMPLATE` variable near the bottom of the script to customize your message. The `{name}` placeholder will be replaced by the applicant's first name.

## Running the Script

Run the script from your terminal:

```bash
python linkedin_bot.py
```

### Dealing with 2FA / Security Checks

When the script attempts to log in, LinkedIn might ask for a 2-Factor Authentication code or present a CAPTCHA. The script is configured to wait (default 30 seconds) on the login step if it detects it wasn't immediately redirected to the feed.

During this time, you must **manually** enter the code or solve the CAPTCHA in the automated Chrome window that opens. Once you pass the security check and reach your feed, the script will automatically continue to the applicants page.

## 🛠 Fixing Selectors (Crucial Step)

LinkedIn frequently changes its website structure (CSS classes, IDs, XPath). The CSS selectors and XPaths provided in `linkedin_bot.py` within the `process_applicants` function are **placeholders** or examples and will likely need to be updated.

### How to Inspect Elements and Update Selectors

To update the script to work with the current LinkedIn UI:

1.  Open Google Chrome and navigate to your job applicants page.
2.  Right-click on the element you need the script to interact with (e.g., an applicant card, the "Uygun/Good fit" button, the "Message" button) and select **Inspect**. This will open the Chrome Developer Tools.
3.  Look at the HTML code. You need to identify a unique class, ID, or structure to target that element.

#### Key Selectors to Update in `linkedin_bot.py`:

*   `applicant_cards_selector`: Targets the list items or containers for each applicant on the left side.
*   `name_element`: Targets the HTML element containing the applicant's name after you click their card.
*   `good_fit_button`: Targets the button used to mark them as a good fit. (Currently uses an XPath looking for the text 'Uygun' or 'Good fit').
*   `message_button`: Targets the button to initiate a message. (Currently uses an XPath looking for the text 'Mesaj' or 'Message').
*   `message_box`: Targets the textarea where the message is typed.
*   `send_button`: Targets the button to send the message.

**Example: Finding a CSS Selector**
If the applicant card looks like this in HTML: `<li class="job-application-card ember-view">...</li>`
Your selector could be: `li.job-application-card`

**Updating the code:**
Find the corresponding variable in `linkedin_bot.py` and update the string value.
```python
applicant_cards_selector = "li.job-application-card" # Update this
```
