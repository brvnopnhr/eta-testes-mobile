from __future__ import annotations

import time

from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

APP_ID = "com.google.android.apps.youtube.music"


class BasePage:
    def __init__(self, driver: WebDriver, timeout: int = 15):
        self.driver = driver
        self.timeout = timeout

    @staticmethod
    def _xpath_text(text: str) -> str:
        if "'" not in text:
            return f"//*[@text='{text}']"
        return f'//*[@text="{text}"]'

    def by_id(self, resource_id: str) -> tuple[str, str]:
        return (AppiumBy.ID, f"{APP_ID}:id/{resource_id}")

    def by_text(self, text: str) -> tuple[str, str]:
        return (AppiumBy.XPATH, self._xpath_text(text))

    def wait(self, locator: tuple[str, str], timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            ec.presence_of_element_located(locator)
        )

    def find(self, locator: tuple[str, str], timeout: int | None = None):
        return self.wait(locator, timeout)

    def find_all(self, locator: tuple[str, str]):
        return self.driver.find_elements(*locator)

    def tap(self, locator: tuple[str, str], timeout: int | None = None):
        self.find(locator, timeout).click()

    def exists(self, locator: tuple[str, str], timeout: int = 5) -> bool:
        try:
            self.wait(locator, timeout)
            return True
        except Exception:
            return False

    def texts(self, locator: tuple[str, str]) -> list[str]:
        return [element.text for element in self.find_all(locator) if element.text]

    # Navegação inferior compartilhada por todas as telas
    def _tab(self, name: str) -> tuple[str, str]:
        return (
            AppiumBy.XPATH,
            f"//*[@resource-id='{APP_ID}:id/text1' and @text='{name}']",
        )

    def is_tab_visible(self, name: str, timeout: int = 5) -> bool:
        return self.exists(self._tab(name), timeout)

    def go_home(self) -> "BasePage":
        self.tap(self._tab("Home"))
        return self

    def go_search(self) -> "BasePage":
        self.tap(self._tab("Search"))
        return self

    def go_library(self) -> "BasePage":
        self.tap(self._tab("Library"))
        return self

    def press_enter(self) -> None:
        self.driver.press_keycode(66)

    def press_back(self) -> None:
        self.driver.press_keycode(4)

    def current_package(self) -> str:
        return self.driver.current_package

    def collapse_status_bar(self) -> None:
        try:
            self.driver.execute_script(
                "mobile: shell",
                {"command": "cmd", "args": ["statusbar", "collapse"]},
            )
        except Exception:
            pass

    def ensure_app_foreground(self, package: str = APP_ID) -> None:
        self.collapse_status_bar()
        for _ in range(3):
            if self.driver.current_package == package:
                break
            self.press_back()
            time.sleep(0.5)
        self.driver.activate_app(package)
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        except Exception:
            pass

    def restart_app(self, package: str = APP_ID) -> None:
        try:
            self.driver.terminate_app(package)
        except Exception:
            pass
        self.driver.activate_app(package)
        time.sleep(4)

    def _tap_home_if_present(self, timeout: int) -> bool:
        try:
            self.wait(self._tab("Home"), timeout)
        except Exception:
            return False
        self.tap(self._tab("Home"))
        return True

    def reset_to_home(self) -> None:
        self.collapse_status_bar()
        self.ensure_app_foreground()
        if self._tap_home_if_present(8):
            return
        # Overlay (ex.: notification shade) ou estado inesperado:
        # o BACK fecha overlays do sistema antes de tentar novamente.
        for _ in range(3):
            self.press_back()
            time.sleep(0.8)
            if self._tap_home_if_present(5):
                return
        # Último recurso: reinicia o app.
        try:
            self.driver.terminate_app(APP_ID)
        except Exception:
            pass
        self.driver.activate_app(APP_ID)
        time.sleep(1)
        self.collapse_status_bar()
        self._tap_home_if_present(15)
