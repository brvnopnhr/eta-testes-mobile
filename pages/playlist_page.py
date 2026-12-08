from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import APP_ID, BasePage


class PlaylistPage(BasePage):
    ADD_A_SONG = (AppiumBy.XPATH, "//*[@text='Add a song']")
    SEARCH_FIELD = (AppiumBy.ID, f"{APP_ID}:id/search_edit_text")
    RESULT_ICONS = (
        AppiumBy.XPATH,
        "//*[@content-desc='Action menu' or @content-desc='Save to playlist']",
    )
    SAVED_SNACKBAR = (AppiumBy.XPATH, "//*[starts-with(@text,'Saved to')]")

    def wait_until_loaded(self, timeout: int = 15) -> "PlaylistPage":
        self.wait(self.ADD_A_SONG, timeout)
        return self

    def is_loaded(self, timeout: int = 5) -> bool:
        return self.exists(self.ADD_A_SONG, timeout)

    def open_add_song(self) -> "PlaylistPage":
        self.tap(self.ADD_A_SONG)
        self.wait(self.SEARCH_FIELD)
        return self

    def search_song(self, query: str) -> "PlaylistPage":
        field = self.wait(self.SEARCH_FIELD)
        field.click()
        field.clear()
        field.send_keys(query)
        self.press_enter()
        self.wait(self.RESULT_ICONS)
        return self

    def add_first_result(self) -> "PlaylistPage":
        icons = self.find_all(self.RESULT_ICONS)
        if not icons:
            raise AssertionError("Nenhum resultado de música encontrado")
        first = min(
            icons,
            key=lambda icon: icon.location["y"] + icon.size["height"] / 2,
        )
        y = int(first.location["y"] + first.size["height"] / 2)
        x = int(self.driver.get_window_size()["width"] * 0.45)
        self.driver.tap([(x, y)])
        return self

    def last_saved_message(self, timeout: int = 10) -> str:
        return self.wait(self.SAVED_SNACKBAR, timeout).text
