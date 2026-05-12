import pytest

from opendart_report_downloader.dart_document import DartDocumentClient
from opendart_report_downloader.errors import ArtifactNotFoundError


FILING_PAGE = """
<script>
node1['dcmNo'] = "9702846";
</script>
<select>
<option value="rcpNo=20240312000736&amp;dcmNo=9702844">감사보고서</option>
<option value="rcpNo=20240312000736&amp;dcmNo=9702870">
    2024.03.12 영업보고서
</option>
<option value="rcpNo=20240312000736&amp;dcmNo=9702868">정관</option>
</select>
"""


class FakeDocumentClient(DartDocumentClient):
    def __init__(self):
        super().__init__()
        self.urls = []

    def _read_text(self, url):
        self.urls.append(url)
        if "dsaf001" in url:
            return FILING_PAGE
        return '<a class="btnFile" href="/pdf/download/pdf.do?rcp_no=20240312000736&amp;dcm_no=9702870"></a>'

    def _read_bytes(self, url):
        self.urls.append(url)
        return b"%PDF-1.7"


def test_selects_main_business_document():
    artifact = FakeDocumentClient().select_business_report("20240312000736")

    assert artifact.dcm_no == "9702846"
    assert artifact.source_route == "main-disclosure"


def test_selects_operating_report_attachment():
    artifact = FakeDocumentClient().select_operating_report("20240312000736")

    assert artifact.dcm_no == "9702870"
    assert artifact.title == "2024.03.12 영업보고서"
    assert artifact.source_route == "attachment"


def test_multiple_operating_report_matches_use_documented_tie_break():
    page = """
<script>node1['dcmNo'] = "9702846";</script>
<option value="rcpNo=20240312000736&amp;dcmNo=9702999">2024.03.12 정정 영업보고서</option>
<option value="rcpNo=20240312000736&amp;dcmNo=9702870">2024.03.12 영업보고서</option>
<option value="rcpNo=20240312000736&amp;dcmNo=9702869">2024.03.12 영업보고서</option>
"""
    client = FakeDocumentClient()
    client.filing_page = lambda rcept_no: page

    artifact = client.select_operating_report("20240312000736")

    assert artifact.dcm_no == "9702869"
    assert artifact.title == "2024.03.12 영업보고서"


def test_download_pdf_uses_link_from_download_page():
    client = FakeDocumentClient()
    artifact = client.select_operating_report("20240312000736")

    assert client.download_pdf(artifact) == b"%PDF-1.7"
    assert client.urls[-1].endswith("/pdf/download/pdf.do?rcp_no=20240312000736&dcm_no=9702870")


def test_download_pdf_rejects_non_pdf_payload():
    client = FakeDocumentClient()
    client._read_bytes = lambda url: b"<html>not found</html>"
    artifact = client.select_operating_report("20240312000736")

    with pytest.raises(ArtifactNotFoundError, match="not a PDF"):
        client.download_pdf(artifact)


def test_operating_report_never_substitutes_parent():
    client = FakeDocumentClient()
    client.filing_page = lambda rcept_no: "<script>node1['dcmNo'] = \"9702846\";</script>"

    with pytest.raises(ArtifactNotFoundError, match="영업보고서"):
        client.select_operating_report("20240312000736")
