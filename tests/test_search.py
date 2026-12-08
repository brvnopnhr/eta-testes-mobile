def test_open_search_screen(search_page):
    search_page.open_from_nav()
    assert search_page.is_loaded()


def test_search_returns_results(search_page):
    search_page.open_from_nav().search("Djavan")

    assert search_page.query_text() == "Djavan"
    assert search_page.results_displayed()


def test_search_with_whitespace_only_is_ignored(search_page):
    search_page.open_from_nav().search("   ")

    assert not search_page.results_displayed(timeout=5)
    assert search_page.is_loaded()


def test_search_with_numeric_query_returns_results(search_page):
    search_page.open_from_nav().search("1989")

    assert search_page.query_text() == "1989"
    assert search_page.results_displayed()
