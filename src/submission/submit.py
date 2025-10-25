import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from .template import (
    incident_description,
    witnesses,
    pcs,
    members,
    parties,
    location,
    repository,
)


def find_nth_input_for_label(webdriver: WebDriver, label_text: str, nth: int = 1):
    label_elt = webdriver.find_element(
        By.XPATH, f"(//label[text()='{label_text}'])[{nth}]"
    )
    input_elt = webdriver.find_element(
        By.CSS_SELECTOR, f"input[aria-labelledby='{label_elt.get_attribute("id")}']"
    )
    return input_elt


def submit_form(
    zone="Zone 1 - Greater Victoria",
    day="26",
    month="9",
):

    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    browser = webdriver.Chrome(options=options)
    browser.get("https://form.123formbuilder.com/6888010/2025-scab-report")

    # Zone
    elt = browser.find_element(By.CSS_SELECTOR, f"input[value='{zone}']")
    elt.click()

    # Picket line location
    browser.find_element(By.ID, "text-00000013").send_keys(location)

    # Date of incident
    elt = browser.find_element(By.ID, "date-0000000f-month")
    elt.click()
    webdriver.ActionChains(browser).send_keys(month).perform()

    elt = browser.find_element(By.ID, "date-0000000f-day")
    elt.click()
    webdriver.ActionChains(browser).send_keys(day).perform()

    elt = browser.find_element(By.ID, "date-0000000f-year")
    elt.click()
    webdriver.ActionChains(browser).send_keys("2025").perform()

    # Time of incident
    elt = browser.find_element(By.ID, "time-00000011-hour")
    elt.click()
    webdriver.ActionChains(browser).send_keys("09").perform()

    elt = browser.find_element(By.ID, "time-00000011-minute")
    elt.click()
    webdriver.ActionChains(browser).send_keys("00").perform()

    elt = browser.find_element(By.ID, "time-00000011-am-pm")
    elt.click()
    webdriver.ActionChains(browser).send_keys("AM").perform()

    # Parties involved
    elt = browser.find_element(By.ID, "text-00000015")
    elt.send_keys(parties)

    # Description of incident
    elt = browser.find_element(By.ID, "textarea-00000017")
    elt.send_keys(incident_description)

    # File upload
    elt = browser.find_element(By.CSS_SELECTOR, "input[type='file']")
    elt.send_keys(
        f"/home/pierre/projects/org-activity-tracker/output/{repository}-2025-{month}-{day}.csv"
    )
    elt.send_keys(
        f"/home/pierre/projects/org-activity-tracker/output/{repository}-2025-{month}-{day}.txt"
    )

    # Witnesses
    elt = browser.find_element(By.ID, "text-0000001b").send_keys(witnesses)

    # Members
    add_member_button = browser.find_element(
        By.XPATH, '//button[text()="Add another member"]'
    )
    for _ in range(len(members) - 1):
        add_member_button.click()
    for index, member in enumerate(members):
        find_nth_input_for_label(browser, "Member name", index + 1).send_keys(member[0])
        find_nth_input_for_label(browser, "Member phone number", index + 1).send_keys(
            member[1]
        )
        find_nth_input_for_label(browser, "Member email", index + 1).send_keys(
            member[2]
        )

    # Picket Captains
    add_pc_button = browser.find_element(
        By.XPATH, '//button[text()="Add another picket captain"]'
    )
    for _ in range(len(pcs) - 1):
        add_pc_button.click()
    for index, pc in enumerate(pcs):
        find_nth_input_for_label(browser, "Picket captain name", index + 1).send_keys(
            pc[0]
        )
        find_nth_input_for_label(
            browser, "Picket captain phone number", index + 1
        ).send_keys(pc[1])
        find_nth_input_for_label(browser, "Picket captain email", index + 1).send_keys(
            pc[2]
        )

    time.sleep(2)

    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    time.sleep(3)

    browser.quit()
    print(
        f"Successfully submitted scabbing incident for {repository} and date 2025-{month}-{day}!"
    )
