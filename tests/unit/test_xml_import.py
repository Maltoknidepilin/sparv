"""Regression checks for explicitly empty XML header metadata."""

from sparv.api import Annotation, Output, Source
from sparv.core.paths import paths
from sparv.modules.dateformat.dateformat import _formatter
from sparv.modules.xml_import.xml_import import SparvXMLParser


def test_empty_headers_create_columns_and_keep_dates_undated(tmp_path, monkeypatch):
    """An all-empty column must exist; a missing element must stay missing."""
    monkeypatch.setattr(paths, "work_dir", tmp_path / "work")
    (tmp_path / "tiny.xml").write_text(
        '<TEI><text><metadata><date/><note>  </note><manuscript name=""/></metadata>'
        '<p>Fyrsti tekstur.</p></text>'
        '<text><metadata><date>1818</date><note/><manuscript name="Savn Svabos"/></metadata>'
        '<p>Annar tekstur.</p></text></TEI>', encoding="utf-8",
    )
    parser = SparvXMLParser(elements=["text", "p"], skip=[], header_elements=["metadata"],
        header_data=["metadata/date as text:date", "metadata/note as text:note",
                     "metadata/manuscript:name as text:manuscript", "metadata/missing as text:missing"],
        source_dir=Source(str(tmp_path)))
    parser.parse("tiny")
    parser.save()
    assert list(Annotation("text:date", "tiny").read()) == ["", "1818"]
    assert list(Annotation("text:note", "tiny").read()) == ["", ""]
    assert list(Annotation("text:manuscript", "tiny").read()) == ["", "Savn Svabos"]
    assert not Annotation("text:missing", "tiny").exists()
    start = Output("text:datefrom", source_file="tiny")
    end = Output("text:dateto", source_file="tiny")
    _formatter(Annotation("text:date", "tiny"), None, start, end, "%Y", "%Y%m%d", None, None, None)
    assert list(Annotation("text:datefrom", "tiny").read()) == ["", "18180101"]
    assert list(Annotation("text:dateto", "tiny").read()) == ["", "18181231"]
