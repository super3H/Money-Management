import json
import os
import re
from datetime import datetime


class KnowledgeBase:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        self.index_path = os.path.join(self.base_dir, "knowledge_index.json")
        self.data = {"documents": [], "index": {}}
        self._load()

    def _load(self):
        if os.path.exists(self.index_path):
            with open(self.index_path, "r", encoding="utf-8") as f:
                self.data = json.load(f)

    def _save(self):
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _tokenize(self, text):
        tokens = re.findall(r"[A-Za-z0-9\u4e00-\u9fa5]+", text.lower())
        return tokens

    def add_documents(self, documents):
        for doc in documents:
            doc_id = len(self.data["documents"])
            record = {
                "id": doc_id,
                "title": doc.get("title", "未命名文档"),
                "date": doc.get("date", datetime.utcnow().strftime("%Y-%m-%d")),
                "content": doc.get("content", ""),
            }
            self.data["documents"].append(record)
            tokens = self._tokenize(record["content"])
            for token in tokens:
                self.data["index"].setdefault(token, {})
                self.data["index"][token][str(doc_id)] = self.data["index"][token].get(str(doc_id), 0) + 1
        self._save()
        return self.data["documents"]

    def search(self, query, top_k=5):
        tokens = self._tokenize(query)
        scores = {}
        for token in tokens:
            postings = self.data["index"].get(token, {})
            for doc_id, freq in postings.items():
                scores[doc_id] = scores.get(doc_id, 0) + freq
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        results = []
        for doc_id, score in ranked[:top_k]:
            doc = self.data["documents"][int(doc_id)]
            results.append(
                {
                    "id": doc["id"],
                    "title": doc["title"],
                    "date": doc["date"],
                    "score": score,
                    "snippet": doc["content"][:200],
                }
            )
        return results
