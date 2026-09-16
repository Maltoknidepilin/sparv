"""Tests for compact Korp corpus metadata."""

from sparv.modules.korp.config import allows_download, build_license


def test_restrictive_or_unknown_rights_disable_downloads() -> None:
    for status in ("restricted", "unknown", " Restricted "):
        assert not allows_download(True, status, "free")
        assert not allows_download(True, "free", status)


def test_free_and_legacy_rights_allow_downloads_unless_explicitly_disabled() -> None:
    assert allows_download(True, "free", "free")
    assert allows_download(True, "", "")
    assert not allows_download(False, "free", "free")


def test_build_license_reuses_tei_label_and_target() -> None:
    assert build_license(
        {"fo": "CC BY 4.0", "en": "CC BY 4.0"},
        "https://creativecommons.org/licenses/by/4.0/",
        None,
    ) == {
        "fao": '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>',
        "eng": '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>',
    }


def test_build_license_uses_concise_override_for_mixed_rights() -> None:
    result = build_license(
        {"fo": "CC0 1.0"},
        "https://creativecommons.org/publicdomain/zero/1.0/",
        {
            "fao": "Íkast frá [Usable](https://www.usable.dev/) eru latin út undir "
            "[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)."
        },
    )
    assert result == {
        "fao": 'Íkast frá <a href="https://www.usable.dev/">Usable</a> eru latin út undir '
        '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>.'
    }


def test_shared_tei_rights_supply_notes_and_translated_link() -> None:
    result = build_license(
        {}, "", None,
        tei_licence_text={"fo": "Nýtslutreytir", "en": "Terms of use"},
        tei_licence_target="https://example.test/rights",
        tei_availability_notes={"fo": "Vardur tekstur.", "en": "Protected text."},
    )
    assert result == {
        "fao": 'Vardur tekstur. <a href="https://example.test/rights">Nýtslutreytir</a>',
        "eng": 'Protected text. <a href="https://example.test/rights">Terms of use</a>',
    }


def test_explicit_korp_rights_do_not_mix_in_shared_rights() -> None:
    shared = {
        "tei_licence_text": {"fo": "SHARED LABEL"},
        "tei_licence_target": "https://example.test/shared",
        "tei_availability_notes": {"fo": "SHARED NOTE"},
    }
    assert build_license(None, None, {"fao": "Custom terms."}, **shared) == {"fao": "Custom terms."}
    assert build_license("Custom label", "https://example.test/custom", None, **shared) == (
        '<a href="https://example.test/custom">Custom label</a>'
    )


def test_shared_rights_support_notes_only_or_untranslated_url() -> None:
    assert build_license(None, None, None, tei_availability_notes={"en": "Research only."}) == {
        "eng": "Research only."
    }
    assert build_license(None, None, None, tei_licence_target="https://example.test/terms") == (
        '<a href="https://example.test/terms">https://example.test/terms</a>'
    )
