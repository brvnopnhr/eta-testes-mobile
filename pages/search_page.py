from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import APP_ID, BasePage


class SearchPage(BasePage):
    SEARCH_FIELD = (AppiumBy.ID, f"{APP_ID}:id/search_edit_text")
    BACK_BUTTON = (AppiumBy.ID, f"{APP_ID}:id/toolbar_back_navigation")

    def open_from_nav(self) -> "SearchPage":
        self.go_search()
        self.wait(self.SEARCH_FIELD)
        return self

    def is_loaded(self) -> bool:
        return self.exists(self.SEARCH_FIELD)

    def search(self, query: str) -> "SearchPage":
        field = self.wait(self.SEARCH_FIELD)
        field.click()
        field.clear()
        field.send_keys(query)
        self.press_enter()
        return self

    def query_text(self) -> str:
        return self.wait(self.SEARCH_FIELD).get_attribute("text")

    def results_displayed(self, timeout: int = 15) -> bool:
        return self.exists(self.by_text("Songs"), timeout)

    def filter_by(self, chip_text: str) -> "SearchPage":
        self.tap(self.by_text(chip_text))
        return self
