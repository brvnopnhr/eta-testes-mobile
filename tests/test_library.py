import os
import time

import pytest

ALLOW_MUTATION = bool(os.getenv("ALLOW_LIBRARY_MUTATION"))
MUTATION_REASON = (
    "Teste mutável: cria e remove uma playlist da conta. "
    "Defina ALLOW_LIBRARY_MUTATION=1 para executar."
)


def _cleanup_playlist(library_page, name):
    try:
        library_page.open_from_nav()
        library_page.clear_filters()
        library_page.delete_playlist(name)
    finally:
        library_page.restart_app()


def test_open_library(library_page):
    library_page.open_from_nav()
    assert library_page.is_loaded()


def test_library_lists_items(library_page):
    library_page.open_from_nav()
    library_page.clear_filters()

    titles = library_page.titles()
    assert titles, "A Library deveria exibir ao menos um item"


def test_filter_library_by_albums(library_page):
    library_page.open_from_nav()
    library_page.clear_filters()
    library_page.filter_by_albums()

    assert library_page.is_filter_active()
    assert library_page.titles(), "O filtro de álbuns deveria exibir itens"
    assert library_page.only_albums(), (
        f"Esperado apenas álbuns, encontrado: {library_page.subtitles()}"
    )


def test_filter_library_by_downloads(library_page):
    library_page.open_from_nav()
    library_page.clear_filters()
    library_page.filter_by_downloads()

    assert library_page.is_downloads_filter_active(), (
        "O filtro de Downloads deveria estar ativo"
    )
    assert library_page.titles(), "Downloads deveria listar conteúdos baixados"


@pytest.mark.skipif(
    not os.getenv("ALLOW_LIBRARY_MUTATION"),
    reason=(
        "Teste destrutivo: remove um álbum salvo da conta. "
        "Defina ALLOW_LIBRARY_MUTATION=1 para executar."
    ),
)
def test_remove_saved_album_from_library(library_page):
    library_page.open_from_nav()
    library_page.clear_filters()
    library_page.filter_by_albums()

    titles_before = library_page.titles()
    assert titles_before, "Precisa haver ao menos um álbum salvo"
    target = titles_before[0]

    library_page.open_action_menu(0)
    assert library_page.is_saved(), "O álbum deveria estar marcado como salvo"
    library_page.toggle_saved()
    library_page.close_menu()

    assert target not in library_page.titles(), (
        f"O álbum '{target}' deveria ter sido removido da biblioteca"
    )


@pytest.mark.skipif(not ALLOW_MUTATION, reason=MUTATION_REASON)
def test_create_playlist(library_page):
    name = f"QA Playlist {int(time.time())}"
    try:
        library_page.open_from_nav()
        library_page.clear_filters()
        library_page.create_playlist(name)

        library_page.open_from_nav()
        assert library_page.has_playlist(name), (
            f"A playlist '{name}' deveria aparecer na Library"
        )
    finally:
        _cleanup_playlist(library_page, name)


@pytest.mark.skipif(not ALLOW_MUTATION, reason=MUTATION_REASON)
def test_add_song_to_playlist(library_page, playlist_page):
    name = f"QA Song {int(time.time())}"
    try:
        library_page.open_from_nav()
        library_page.clear_filters()
        library_page.create_playlist(name)
        playlist_page.wait_until_loaded()

        playlist_page.open_add_song()
        playlist_page.search_song("Djavan")
        playlist_page.add_first_result()

        assert playlist_page.last_saved_message() == f"Saved to {name}", (
            "A faixa deveria ter sido adicionada à playlist recém-criada"
        )
    finally:
        _cleanup_playlist(library_page, name)


def test_create_playlist_without_title_is_disabled(library_page):
    library_page.open_from_nav()
    library_page.clear_filters()
    library_page.open_new_playlist_form()

    assert not library_page.is_create_enabled(), (
        "Sem título, o botão Create deveria estar desabilitado"
    )

    library_page.set_playlist_name("   ")
    assert not library_page.is_create_enabled(), (
        "Com título apenas de espaços, Create deveria continuar desabilitado"
    )

    library_page.cancel_new_playlist()
