import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from modules import Analyzer, DataCollector, KnowledgeBase, UpdateScheduler
from modules.storage import load_store, save_store, today_key, get_model_config, set_model_config


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STATIC_DIR = BASE_DIR
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)


collector = DataCollector()
knowledge = KnowledgeBase(DATA_DIR)
analyzer = Analyzer()
scheduler = UpdateScheduler(collector, analyzer, knowledge, interval_seconds=3600)


def _json_response(handler, payload, status=200):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def _load_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    if length == 0:
        return {}
    body = handler.rfile.read(length).decode("utf-8")
    return json.loads(body)


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        root = STATIC_DIR
        path = path.split("?", 1)[0]
        path = path.lstrip("/")
        return os.path.join(root, path)

    def do_GET(self):
        if self.path.startswith("/api/overview"):
            query = parse_qs(urlparse(self.path).query)
            date_key = query.get("date", [today_key()])[0]
            store = load_store()
            snapshot = store["snapshots"].get(date_key)
            if not snapshot:
                if date_key == today_key():
                    collected = collector.collect(date_key)
                    knowledge_hits = knowledge.search("投资")
                    analysis = analyzer.summarize(collected, knowledge_hits, date_key)
                    recommendations = analyzer.recommend(analysis)
                    snapshot = {
                        "date": date_key,
                        "collection": collected,
                        "knowledge": knowledge_hits,
                        "analysis": analysis,
                        "recommendation": recommendations,
                        "updated_at": collected["date"],
                    }
                    store["snapshots"][date_key] = snapshot
                    save_store(store)
                else:
                    snapshot = {
                        "date": date_key,
                        "collection": {"reports": [], "news": [], "date": date_key},
                        "knowledge": [],
                        "analysis": {
                            "date": date_key,
                            "provider": analyzer.provider,
                            "headline": "暂无分析",
                            "highlights": [],
                        },
                        "recommendation": [],
                        "updated_at": date_key,
                    }
            _json_response(self, snapshot)
            return
        if self.path.startswith("/api/knowledge/search"):
            query = parse_qs(urlparse(self.path).query)
            keyword = query.get("q", [""])[0]
            results = knowledge.search(keyword)
            _json_response(self, {"query": keyword, "results": results})
            return
        if self.path.startswith("/api/providers"):
            _json_response(self, {"providers": ["deepseek", "chatgpt", "gemini", "glm4.7", "minimax"]})
            return
        if self.path.startswith("/api/available-dates"):
            store = load_store()
            dates = []
            for date_key, snapshot in store.get("snapshots", {}).items():
                collection = snapshot.get("collection", {})
                knowledge_hits = snapshot.get("knowledge", [])
                analysis = snapshot.get("analysis", {})
                recommendation = snapshot.get("recommendation", [])
                has_content = (
                    len(collection.get("reports", [])) > 0
                    or len(collection.get("news", [])) > 0
                    or len(knowledge_hits) > 0
                    or len(analysis.get("highlights", [])) > 0
                    or len(recommendation) > 0
                )
                if has_content:
                    dates.append(date_key)
            dates.sort(reverse=True)
            _json_response(self, {"dates": dates})
            return
        if self.path.startswith("/api/model-config"):
            query = parse_qs(urlparse(self.path).query)
            provider = query.get("provider", ["deepseek"])[0]
            config = get_model_config(provider)
            _json_response(self, {"provider": provider, **config})
            return
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/collect":
            collected = collector.collect()
            _json_response(self, collected)
            return
        if self.path == "/api/knowledge/ingest":
            body = _load_body(self)
            documents = body.get("documents", [])
            added = knowledge.add_documents(collector.ingest_documents(documents))
            _json_response(self, {"added": len(added)})
            return
        if self.path == "/api/knowledge/ingest-files":
            body = _load_body(self)
            paths = body.get("paths", [])
            docs = collector.collect_from_files(paths)
            added = knowledge.add_documents(docs)
            _json_response(self, {"added": len(added), "status": "ok"})
            return
        if self.path == "/api/analyze":
            body = _load_body(self)
            provider = body.get("provider") or "deepseek"
            analyzer.provider = provider
            config = get_model_config(provider)
            store = load_store()
            date_key = body.get("date", today_key())
            snapshot = store["snapshots"].get(date_key)
            if not snapshot:
                if date_key == today_key():
                    collected = collector.collect(date_key)
                    knowledge_hits = knowledge.search("投资")
                else:
                    collected = {"reports": [], "news": [], "date": date_key}
                    knowledge_hits = []
            else:
                collected = snapshot["collection"]
                knowledge_hits = snapshot["knowledge"]
            analysis = analyzer.summarize(collected, knowledge_hits, date_key)
            recommendations = analyzer.recommend(analysis)
            _json_response(self, {"analysis": analysis, "recommendation": recommendations, "config": config})
            return
        if self.path == "/api/model-config":
            body = _load_body(self)
            provider = body.get("provider") or "deepseek"
            config = {
                "apiKey": body.get("apiKey", ""),
                "baseUrl": body.get("baseUrl", ""),
                "updatedAt": body.get("updatedAt") or today_key(),
            }
            set_model_config(provider, config)
            _json_response(self, {"status": "ok", "provider": provider})
            return
        self.send_error(404)


def run():
    scheduler.start()
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    server.serve_forever()


if __name__ == "__main__":
    run()
