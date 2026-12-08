import os
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

from pages import HomePage, LibraryPage, PlaylistPage, SearchPage


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)


_load_env_file(Path(__file__).with_name(".env"))

APPIUM_SERVER_URL = os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723")


def build_options() -> UiAutomator2Options:
    options = UiAutomator2Options()
    options.platform_name = os.getenv("PLATFORM_NAME", "Android")
    options.device_name = os.getenv("DEVICE_NAME", "Android")
    options.automation_name = os.getenv("AUTOMATION_NAME", "UiAutomator2")
    options.app_package = os.getenv(
        "APP_PACKAGE", "com.google.android.apps.youtube.music"
    )
    options.app_activity = os.getenv("APP_ACTIVITY", ".activities.MusicActivity")
    options.no_reset = True
    options.new_command_timeout = 120
    return options


@pytest.fixture(scope="session")
def driver():
    drv = webdriver.Remote(APPIUM_SERVER_URL, options=build_options())
    drv.implicitly_wait(10)
    yield drv
    drv.quit()


@pytest.fixture
def home_page(driver) -> HomePage:
    return HomePage(driver)


@pytest.fixture
def search_page(driver) -> SearchPage:
    return SearchPage(driver)


@pytest.fixture
def library_page(driver) -> LibraryPage:
    return LibraryPage(driver)


@pytest.fixture
def playlist_page(driver) -> PlaylistPage:
    return PlaylistPage(driver)


@pytest.fixture(autouse=True)
def start_on_home(home_page):
    home_page.reset_to_home()
    yield


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    css_option = getattr(config.option, "css", None)
    css_file = Path(__file__).with_name("assets") / "report.css"
    if css_option is not None and css_file.exists():
        if str(css_file) not in css_option:
            css_option.append(str(css_file))


def pytest_html_report_title(report):
    report.title = "YouTube Music — Relatório de Testes (Appium)"


def pytest_metadata(metadata, config):
    metadata["Device"] = os.getenv("DEVICE_NAME", "Android")
    metadata["App"] = os.getenv("APP_PACKAGE", "com.google.android.apps.youtube.music")
    metadata["Automation"] = os.getenv("AUTOMATION_NAME", "UiAutomator2")
    metadata["Appium Server"] = os.getenv(
        "APPIUM_SERVER_URL", "http://127.0.0.1:4723"
    )
    metadata.pop("Packages", None)
