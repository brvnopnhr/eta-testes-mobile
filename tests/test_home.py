def test_home_is_displayed(home_page):
    assert home_page.is_loaded()


def test_bottom_navigation_has_all_tabs(home_page):
    for tab in ("Home", "Search", "Library"):
        assert home_page.is_tab_visible(tab), f"A aba {tab} deveria estar visível"
