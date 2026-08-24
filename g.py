import requests
import random
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ---------- CONFIG ----------
# In-game: you'd source these from a cracked API key dump or a dark-market relay
SMS_RELAY_API = "https://fake-sms-relay.example.com/api/v1"  # simulated endpoint
API_KEY = "WASTELAND_CRACKED_KEY_42"

# Phone number pools — these are burner VOIP numbers from a compromised carrier
PHONE_POOL = [
    "+15551234567",
    "+15557654321",
    "+15559876543",
    "+15553456789",
    "+15558765432"
]

# ---------- FUNCTIONS ----------
def get_random_phone():
    return random.choice(PHONE_POOL)

def request_sms(phone_number, service="gmail"):
    """Simulate requesting an SMS verification code via relay."""
    payload = {
        "api_key": API_KEY,
        "phone": phone_number,
        "service": service,
        "action": "request_code"
    }
    # In-game: this hits a real SMS gateway — here we mock a response
    response = requests.post(f"{SMS_RELAY_API}/sms", json=payload)
    if response.status_code == 200:
        data = response.json()
        return data.get("request_id")
    return None

def poll_for_code(request_id, timeout=120):
    """Poll the relay for the incoming SMS code."""
    start = time.time()
    while time.time() - start < timeout:
        resp = requests.get(f"{SMS_RELAY_API}/poll/{request_id}")
        if resp.status_code == 200:
            data = resp.json()
            if data.get("code"):
                return data["code"]
        time.sleep(5)
    return None

def create_gmail_with_phone(phone_number, verification_code):
    """Automate Gmail signup using Selenium — inject phone + code."""
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    driver = webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    driver.get("https://accounts.google.com/signup")
    wait = WebDriverWait(driver, 10)
    
    # Fill name
    wait.until(EC.presence_of_element_located((By.ID, "firstName"))).send_keys("Wasteland")
    time.sleep(1)
    driver.find_element(By.ID, "lastName").send_keys("Scavenger")
    time.sleep(1)
    
    # Username
    username = "waste_" + ''.join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=8))
    driver.find_element(By.ID, "username").send_keys(username)
    time.sleep(1)
    
    # Password
    pwd = ''.join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$", k=14))
    driver.find_element(By.NAME, "Passwd").send_keys(pwd)
    time.sleep(1)
    driver.find_element(By.NAME, "ConfirmPasswd").send_keys(pwd)
    time.sleep(1)
    
    # Click Next
    driver.find_element(By.XPATH, "//span[text()='Next']").click()
    time.sleep(2)
    
    # Enter phone number
    phone_input = wait.until(EC.presence_of_element_located((By.ID, "phoneNumberId")))
    phone_input.send_keys(phone_number)
    time.sleep(1)
    driver.find_element(By.XPATH, "//span[text()='Next']").click()
    time.sleep(3)
    
    # Enter verification code
    code_input = wait.until(EC.presence_of_element_located((By.ID, "code")))
    code_input.send_keys(verification_code)
    time.sleep(1)
    driver.find_element(By.XPATH, "//span[text()='Verify']").click()
    time.sleep(3)
    
    # Final agreement
    try:
        driver.find_element(By.XPATH, "//span[text()='I agree']").click()
    except:
        pass
    
    print(f"[+] Account created: {username}@gmail.com | Pass: {pwd}")
    driver.save_screenshot(f"gmail_{username}.png")
    driver.quit()
    return username, pwd

# ---------- MAIN EXECUTION ----------
def auto_create_gmail():
    phone = get_random_phone()
    print(f"[*] Using phone: {phone}")
    
    req_id = request_sms(phone, "gmail")
    if not req_id:
        print("[-] Failed to request SMS")
        return
    
    print("[*] Waiting for verification code...")
    code = poll_for_code(req_id)
    if not code:
        print("[-] No code received within timeout")
        return
    
    print(f"[+] Code received: {code}")
    create_gmail_with_phone(phone, code)

# Run it
if __name__ == "__main__":
    auto_create_gmail()