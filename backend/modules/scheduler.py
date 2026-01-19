import threading
from datetime import datetime
from .storage import load_store, save_store


class UpdateScheduler:
    def __init__(self, collector, analyzer, knowledge, interval_seconds=3600):
        self.collector = collector
        self.analyzer = analyzer
        self.knowledge = knowledge
        self.interval_seconds = interval_seconds
        self.timer = None
        self.running = False

    def _run_once(self):
        store = load_store()
        collected = self.collector.collect()
        knowledge_hits = self.knowledge.search("投资")
        analysis = self.analyzer.summarize(collected, knowledge_hits, collected["date"])
        recommendations = self.analyzer.recommend(analysis)
        snapshot = {
            "date": collected["date"],
            "collection": collected,
            "knowledge": knowledge_hits,
            "analysis": analysis,
            "recommendation": recommendations,
            "updated_at": datetime.utcnow().isoformat(),
        }
        store["snapshots"][collected["date"]] = snapshot
        save_store(store)

    def _loop(self):
        if not self.running:
            return
        self._run_once()
        self.timer = threading.Timer(self.interval_seconds, self._loop)
        self.timer.daemon = True
        self.timer.start()

    def start(self):
        if self.running:
            return
        self.running = True
        self._loop()

    def stop(self):
        self.running = False
        if self.timer:
            self.timer.cancel()
