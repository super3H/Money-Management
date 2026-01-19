import io
import os
import urllib.request
from datetime import datetime
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        text = data.strip()
        if text:
            self.parts.append(text)

    def text(self):
        return " ".join(self.parts)


class DataCollector:
    def __init__(self, sources=None):
        self.sources = sources or {
            "reports": [
                {"name": "UBS 投行研报洞察", "url": "https://www.ubs.com/global/en/investment-bank/insights-and-data/global-research.html"},
                {"name": "UBS 投行洞察中心", "url": "https://www.ubs.com/global/en/investment-bank/insights-and-data.html"},
                {"name": "汇丰全球研究", "url": "https://www.gbm.hsbc.com/en-gb/campaigns/global-research"},
                {"name": "汇丰研究开放内容", "url": "https://www.gbm.hsbc.com/en-gb/campaigns/global-research/open-pass"},
            ],
            "news": [
                {"name": "Example Finance News", "url": "https://example.com"},
            ],
        }

    def fetch_url(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            content_type = resp.headers.get("Content-Type", "")
            data = resp.read()
        return data, content_type

    def parse_html(self, data):
        parser = _TextExtractor()
        parser.feed(data.decode("utf-8", errors="ignore"))
        return parser.text()

    def parse_pdf(self, data):
        try:
            import PyPDF2
        except Exception:
            return ""
        reader = PyPDF2.PdfReader(io.BytesIO(data))
        texts = []
        for page in reader.pages:
            texts.append(page.extract_text() or "")
        return " ".join(texts)

    def parse_excel(self, data, extension):
        try:
            import openpyxl
        except Exception:
            return ""
        temp = self._write_temp(data, extension)
        workbook = openpyxl.load_workbook(temp, data_only=True)
        texts = []
        for sheet in workbook.worksheets:
            for row in sheet.iter_rows(values_only=True):
                row_text = " ".join([str(cell) for cell in row if cell is not None])
                if row_text:
                    texts.append(row_text)
        if os.path.exists(temp):
            os.remove(temp)
        return " ".join(texts)

    def _write_temp(self, data, extension):
        temp_path = os.path.join(os.path.dirname(__file__), f"_temp_{datetime.utcnow().timestamp()}.{extension}")
        with open(temp_path, "wb") as f:
            f.write(data)
        return temp_path

    def parse_file(self, file_path):
        if not os.path.exists(file_path):
            return {"status": "missing", "text": ""}
        with open(file_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(file_path)[1].lower().strip(".")
        if ext in ["html", "htm"]:
            return {"status": "ok", "text": self.parse_html(data)}
        if ext == "pdf":
            return {"status": "ok" if self.parse_pdf(data) else "needs_parser", "text": self.parse_pdf(data)}
        if ext in ["xls", "xlsx"]:
            return {"status": "ok" if self.parse_excel(data, ext) else "needs_parser", "text": self.parse_excel(data, ext)}
        return {"status": "unsupported", "text": ""}

    def collect(self, date_key=None):
        date_key = date_key or datetime.utcnow().strftime("%Y-%m-%d")
        reports = []
        for item in self.sources["reports"]:
            data, content_type = self.fetch_url(item["url"])
            text = ""
            if "html" in content_type:
                text = self.parse_html(data)
            reports.append(
                {
                    "title": item["name"],
                    "source": item["url"],
                    "date": date_key,
                    "content": text[:2000],
                }
            )
        news = []
        for item in self.sources["news"]:
            data, content_type = self.fetch_url(item["url"])
            text = ""
            if "html" in content_type:
                text = self.parse_html(data)
            news.append(
                {
                    "title": item["name"],
                    "source": item["url"],
                    "date": date_key,
                    "content": text[:2000],
                }
            )
        return {"reports": reports, "news": news, "date": date_key}

    def ingest_documents(self, documents):
        enriched = []
        date_key = datetime.utcnow().strftime("%Y-%m-%d")
        for doc in documents:
            text = doc.get("content", "")
            enriched.append(
                {
                    "title": doc.get("title", "本地文档"),
                    "date": doc.get("date", date_key),
                    "content": text,
                }
            )
        return enriched

    def collect_from_files(self, paths):
        results = []
        date_key = datetime.utcnow().strftime("%Y-%m-%d")
        for path in paths:
            parsed = self.parse_file(path)
            results.append(
                {
                    "title": os.path.basename(path),
                    "date": date_key,
                    "status": parsed["status"],
                    "content": parsed["text"][:2000],
                }
            )
        return results
