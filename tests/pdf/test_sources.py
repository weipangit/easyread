import unittest

from easyread.pdf import sources


class PageMetaTest(unittest.TestCase):
    def test_apostrophes_and_quotes_inside_content_are_kept(self):
        page = """
        <meta name="citation_title" content="Don't Stop Pretraining: Adapt Language Models to Domains and Tasks">
        <meta name="citation_author" content="O'Brien, Sean">
        <meta content='Say "hi" to transformers' property='og:title'>
        """
        tags = sources._page_meta(page)
        self.assertEqual(tags["citation_title"], ["Don't Stop Pretraining: Adapt Language Models to Domains and Tasks"])
        self.assertEqual(tags["citation_author"], ["O'Brien, Sean"])
        self.assertEqual(tags["og:title"], ['Say "hi" to transformers'])

    def test_entities_and_attribute_order(self):
        page = """
        <meta name="citation_pdf_url" content="https://example.org/paper.pdf?a=1&amp;b=2">
        <meta content="Attention Is All You Need" name="citation_title">
        """
        tags = sources._page_meta(page)
        self.assertEqual(tags["citation_pdf_url"], ["https://example.org/paper.pdf?a=1&b=2"])
        self.assertEqual(tags["citation_title"], ["Attention Is All You Need"])


class DirectHostPdfRewriteTest(unittest.TestCase):
    def test_github_blob_and_raw_pdf_rewrite(self):
        called = []

        def fake_pdf(url):
            called.append(url)
            return b"%PDF-1.7\n"

        orig = sources._pdf
        sources._pdf = fake_pdf
        try:
            blob_url = "https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax_M4_Technical_Report.pdf"
            data, name, meta = sources.fetch(blob_url)
            self.assertEqual(data, b"%PDF-1.7\n")
            self.assertEqual(name, "MiniMax_M4_Technical_Report.pdf")
            self.assertEqual(meta, {"url": blob_url})
            self.assertEqual(
                called[-1],
                "https://raw.githubusercontent.com/MiniMax-AI/MiniMax-M4/main/docs/MiniMax_M4_Technical_Report.pdf",
            )

            raw_url = "https://github.com/org/repo/raw/v1.0/paper.pdf?download=1"
            _, name2, _ = sources.fetch(raw_url)
            self.assertEqual(name2, "paper.pdf")
            self.assertEqual(called[-1], "https://raw.githubusercontent.com/org/repo/v1.0/paper.pdf")
        finally:
            sources._pdf = orig

    def test_huggingface_blob_pdf_rewrite(self):
        called = []

        def fake_pdf(url):
            called.append(url)
            return b"%PDF-1.7\n"

        orig = sources._pdf
        sources._pdf = fake_pdf
        try:
            hf_url = "https://huggingface.co/org/model/blob/main/report.pdf"
            data, name, meta = sources.fetch(hf_url)
            self.assertEqual(data, b"%PDF-1.7\n")
            self.assertEqual(name, "report.pdf")
            self.assertEqual(meta, {"url": hf_url})
            self.assertEqual(called[-1], "https://huggingface.co/org/model/resolve/main/report.pdf")
        finally:
            sources._pdf = orig

if __name__ == "__main__":
    unittest.main()
