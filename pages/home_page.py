from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import APP_ID, BasePage


class HomePage(BasePage):
    ACTIVITY_FEED = (AppiumBy.XPATH, "//*[@content-desc='Activity feed']")
    ACCOUNT_MENU = (AppiumBy.ID, f"{APP_ID}:id/avatar_menu_button")

    def is_loaded(self) -> bool:
        return self.exists(self.ACTIVITY_FEED) and self.exists(self.ACCOUNT_MENU)

    def open_account_menu(self) -> "HomePage":
        self.tap(self.ACCOUNT_MENU)
        return self
