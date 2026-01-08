import os
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


DEFAULT_URL = "http://192.168.0.1"


def find_brave_binary():
    candidates = [
        Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"),
        Path(r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe"),
    ]
    env_path = os.environ.get("BRAVE_BINARY")
    if env_path:
        candidates.insert(0, Path(env_path))
    for path in candidates:
        if path.exists():
            return str(path)
    return None


def build_driver():
    options = Options()
    brave_binary = find_brave_binary()
    if not brave_binary:
        raise FileNotFoundError(
            "Brave binary not found. Set BRAVE_BINARY env var to the full path."
        )
    options.binary_location = brave_binary
    options.add_argument("--no-first-run")
    options.add_argument("--disable-dev-shm-usage")

    return webdriver.Chrome(options=options)


def main():
    target_url = os.environ.get("TARGET_URL", DEFAULT_URL)
    driver = build_driver()
    try:
        driver.get(target_url)
        wait = WebDriverWait(driver, 10)
        wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        user_field = wait.until(
            lambda d: d.find_element(By.CSS_SELECTOR, "input#userName.text")
        )
        pass_field = wait.until(
            lambda d: d.find_element(By.CSS_SELECTOR, "input#pcPassword.text")
        )
        user_field.clear()
        user_field.send_keys("admin")
        pass_field.clear()
        pass_field.send_keys("admin")

        login_btn = wait.until(
            lambda d: d.find_element(By.CSS_SELECTOR, "label#loginBtn.loginBtn")
        )
        login_btn.click()
        time.sleep(2)

        wait.until(EC.presence_of_element_located((By.NAME, "bottomLeftFrame")))

        def switch_to_frame(name):
            driver.switch_to.default_content()
            WebDriverWait(driver, 10).until(
                EC.frame_to_be_available_and_switch_to_it((By.NAME, name))
            )

        def click_menu(selector):
            switch_to_frame("bottomLeftFrame")
            WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            ).click()

        def find_in_main(selector):
            switch_to_frame("mainFrame")
            return WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )

        def accept_alert(delay_before=1, delay_after=0, timeout=5, required=False):
            time.sleep(delay_before)
            try:
                WebDriverWait(driver, timeout).until(EC.alert_is_present())
                driver.switch_to.alert.accept()
            except Exception:
                if required:
                    raise
            if delay_after:
                time.sleep(delay_after)

        def set_input(selector, value, wait_enabled=True, enable_via_js=False):
            field = find_in_main(selector)
            WebDriverWait(driver, 10).until(lambda d: field.is_displayed())
            if enable_via_js:
                driver.execute_script(
                    "arguments[0].removeAttribute('disabled');"
                    "arguments[0].removeAttribute('readonly');",
                    field,
                )
            if wait_enabled:
                WebDriverWait(driver, 10).until(lambda d: field.is_enabled())
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", field)
            field.click()
            field.clear()
            field.send_keys(value)
            return field

        click_menu("a#a15.L1")
        time.sleep(2)
        find_in_main(
            'input[name="dhcpserver"][type="radio"][value="0"]'
        ).click()
        time.sleep(2)
        find_in_main(
            'input[name="Save"][type="submit"].buttonBig[value="Salvar"]'
        ).click()
        time.sleep(2)
        accept_alert(delay_before=2, delay_after=5, timeout=8)

        click_menu("a#a7.L1")
        time.sleep(2)
        click_menu("a#a9.L1")
        time.sleep(1)
        set_input('input#pskSecret.text', "1030405060")
        find_in_main('input#Save.buttonBig[type="submit"][value="Salvar"]').click()
        accept_alert(delay_before=2, delay_after=5, timeout=8)

        click_menu("a#a8.L1")
        time.sleep(2)
        find_in_main(
            'input#wdsbrl[type="checkbox"][name="wdsbrl"]'
        ).click()
        time.sleep(2)

        switch_to_frame("mainFrame")
        survey_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input#survey.button"))
        )
        main_handle = driver.current_window_handle
        handles_before = set(driver.window_handles)
        survey_btn.click()
        time.sleep(2)
        handles_after = set(driver.window_handles)
        popup_handle = next(iter(handles_after - handles_before), None)
        if popup_handle:
            driver.switch_to.window(popup_handle)

        def normalize_bssid(value):
            return value.strip().lower().replace("-", "").replace(":", "")

        target_bssid = normalize_bssid("D8-07-B6-8A-93-4D")
        rows = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "tr[align='center']"))
        )
        connect_link = None
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) < 2:
                continue
            row_bssid = normalize_bssid(cells[1].text)
            if row_bssid == target_bssid:
                connect_link = row.find_element(By.XPATH, ".//a[normalize-space()='Conectar']")
                break
        if not connect_link:
            raise RuntimeError("BSSID D8-07-B6-8A-93-4D nao encontrado na lista.")
        connect_link.click()
        time.sleep(5)

        if popup_handle and popup_handle in driver.window_handles:
            driver.close()
            driver.switch_to.window(main_handle)

        set_input("input#keytext.text", "1030405060", wait_enabled=False, enable_via_js=True)
        time.sleep(1)
        set_input("input#ssid1.text", "PNG")
        time.sleep(1)
        find_in_main("input#Save.buttonBig").click()
        accept_alert(delay_before=2, delay_after=5, timeout=8)

        click_menu("a#a48.L1")
        time.sleep(2)
        click_menu("a#a54.L1")
        time.sleep(2)
        find_in_main("input#reboot.buttonBig").click()
        accept_alert(delay_before=2, timeout=8, required=True)
        time.sleep(50)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
