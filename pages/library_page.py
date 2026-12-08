import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import APP_ID, BasePage

ALBUM_SUBTITLE_PREFIXES = ("Album", "Single", "EP")


class LibraryPage(BasePage):
    HEADER = (AppiumBy.XPATH, "//*[@text='Library']")
    NEW_BUTTON = (AppiumBy.ID, f"{APP_ID}:id/floating_action_button")
    TITLE = (AppiumBy.ID, f"{APP_ID}:id/title")
    SUBTITLE = (AppiumBy.ID, f"{APP_ID}:id/subtitle")
    ANY_FILTER_CHIP = (AppiumBy.XPATH, "//*[starts-with(@content-desc,'Show')]")
    CLEAR_FILTERS = (AppiumBy.XPATH, "//*[@content-desc='Clear filters']")
    DOWNLOADED_CHIP = (
        AppiumBy.XPATH,
        "//*[starts-with(@content-desc,'Show downloaded')]",
    )
    ACTION_MENU = (AppiumBy.XPATH, "//*[@content-desc='Action menu']")
    SAVED_TOGGLE = (
        AppiumBy.XPATH,
        "//*[@content-desc='Saved' or @content-desc='Save']",
    )
    CLOSE_MENU = (AppiumBy.XPATH, "//*[@content-desc='Close']")
    NEW_SHEET_ROWS = (
        AppiumBy.XPATH,
        f"//*[@resource-id='{APP_ID}:id/bottom_sheet_list']"
        "//android.view.ViewGroup[@clickable='true']",
    )
    EDIT_SHEET_ROWS = (
        AppiumBy.XPATH,
        f"//*[@resource-id='{APP_ID}:id/design_bottom_sheet']"
        "//android.view.ViewGroup[@clickable='true']",
    )
    NAME_FIELD = (AppiumBy.CLASS_NAME, "android.widget.EditText")
    CREATE_BUTTON = (AppiumBy.XPATH, "//*[@content-desc='Create']")
    CANCEL_BUTTON = (AppiumBy.XPATH, "//*[@content-desc='Cancel']")
    EDIT_PLAYLIST_OPTION = (AppiumBy.XPATH, "//*[@text='Edit playlist']")
    ADD_A_SONG = (AppiumBy.XPATH, "//*[@text='Add a song']")
    DELETE_CONFIRM = (AppiumBy.XPATH, "//*[@text='Delete this playlist?']")
    DELETE_BUTTON = (AppiumBy.XPATH, "//android.widget.Button[@text='Delete']")

    def open_from_nav(self) -> "LibraryPage":
        self.go_library()
        self.wait(self.ANY_FILTER_CHIP)
        return self

    def is_loaded(self) -> bool:
        return self.exists(self.ANY_FILTER_CHIP)

    def titles(self) -> list[str]:
        return self.texts(self.TITLE)

    def subtitles(self) -> list[str]:
        return self.texts(self.SUBTITLE)

    def has_item(self, title: str) -> bool:
        return title in self.titles()

    def has_playlist(self, title: str) -> bool:
        return self.has_item(title)

    # --- Filtros da barra superior -------------------------------------
    def _chip(self, content_desc: str) -> tuple[str, str]:
        return (AppiumBy.XPATH, f"//*[@content-desc='{content_desc}']")

    def _filter_row_y(self) -> int | None:
        for locator in (self.CLEAR_FILTERS, self.ANY_FILTER_CHIP):
            if self.exists(locator, 2):
                rect = self.find(locator).rect
                return rect["y"] + rect["height"] // 2
        return None

    def scroll_filter_bar_to_start(self) -> None:
        y = self._filter_row_y()
        if y is None:
            return
        width = self.driver.get_window_size()["width"]
        for _ in range(3):
            self.driver.swipe(60, y, width - 60, y, 250)
            time.sleep(0.3)

    def clear_filters(self) -> "LibraryPage":
        self.scroll_filter_bar_to_start()
        if self.exists(self.CLEAR_FILTERS, 2):
            self.tap(self.CLEAR_FILTERS)
            time.sleep(1.5)
        return self

    def filter_by(self, content_desc: str) -> "LibraryPage":
        self.scroll_filter_bar_to_start()
        self.tap(self._chip(content_desc))
        time.sleep(2)
        return self

    def filter_by_albums(self) -> "LibraryPage":
        return self.filter_by("Show albums")

    def filter_by_downloads(self) -> "LibraryPage":
        return self.filter_by("Show downloads")

    def is_filter_active(self) -> bool:
        return self.exists(self.CLEAR_FILTERS, 2)

    def is_downloads_filter_active(self) -> bool:
        return self.exists(self.DOWNLOADED_CHIP, 2)

    def only_albums(self) -> bool:
        subtitles = self.subtitles()
        return bool(subtitles) and all(
            subtitle.startswith(ALBUM_SUBTITLE_PREFIXES) for subtitle in subtitles
        )

    # --- Playlists -----------------------------------------------------
    def scroll_list_to_top(self) -> "LibraryPage":
        cx = self.driver.get_window_size()["width"] // 2
        for _ in range(3):
            self.driver.swipe(cx, 700, cx, 1700, 300)
            time.sleep(0.3)
        return self

    def open_new_playlist_form(self) -> "LibraryPage":
        self.tap(self.NEW_BUTTON)
        self.wait(self.NEW_SHEET_ROWS)
        self.find_all(self.NEW_SHEET_ROWS)[0].click()
        self.wait(self.NAME_FIELD)
        return self

    def set_playlist_name(self, name: str) -> "LibraryPage":
        field = self.wait(self.NAME_FIELD)
        field.click()
        field.send_keys(name)
        return self

    def is_create_enabled(self) -> bool:
        return self.find(self.CREATE_BUTTON).is_enabled()

    def cancel_new_playlist(self) -> "LibraryPage":
        if self.exists(self.CANCEL_BUTTON, 2):
            self.tap(self.CANCEL_BUTTON)
            time.sleep(1)
        return self

    def create_playlist(self, name: str) -> "LibraryPage":
        self.open_new_playlist_form()
        self.set_playlist_name(name)
        time.sleep(0.8)
        self.tap(self.CREATE_BUTTON)
        self.wait(self.ADD_A_SONG)
        return self

    def _action_menu_for_title(self, title: str):
        element = self.wait(self.by_text(title))
        center = element.location["y"] + element.size["height"] / 2
        menus = self.find_all(self.ACTION_MENU)
        if not menus:
            raise AssertionError("Nenhum menu de ações encontrado na biblioteca")
        return min(
            menus,
            key=lambda menu: abs(
                menu.location["y"] + menu.size["height"] / 2 - center
            ),
        )

    def _edit_sheet_rows(self):
        rows = self.find_all(self.EDIT_SHEET_ROWS)
        return rows or self.find_all(self.NEW_SHEET_ROWS)

    def delete_playlist(self, title: str) -> "LibraryPage":
        self.scroll_list_to_top()
        self._action_menu_for_title(title).click()
        time.sleep(1)
        self.tap(self.EDIT_PLAYLIST_OPTION)
        time.sleep(1)
        rows = self._edit_sheet_rows()
        if not rows:
            raise AssertionError("Opções de edição da playlist não encontradas")
        rows[-1].click()
        time.sleep(1)
        self.wait(self.DELETE_CONFIRM)
        self.tap(self.DELETE_BUTTON)
        time.sleep(1.5)
        return self

    # --- Menu de opções de um item -------------------------------------
    def open_action_menu(self, index: int = 0) -> "LibraryPage":
        menus = self.find_all(self.ACTION_MENU)
        if not menus:
            raise AssertionError("Nenhum menu de ações encontrado na biblioteca")
        menus[index].click()
        time.sleep(1)
        return self

    def is_saved(self) -> bool:
        return self.exists(self.SAVED_TOGGLE, 3)

    def toggle_saved(self) -> "LibraryPage":
        self.tap(self.SAVED_TOGGLE)
        time.sleep(1.5)
        return self

    def close_menu(self) -> "LibraryPage":
        if self.exists(self.CLOSE_MENU, 2):
            self.tap(self.CLOSE_MENU)
            time.sleep(1)
        return self
