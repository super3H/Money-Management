from datetime import datetime
from .providers import build_insights


class Analyzer:
    def __init__(self, provider="deepseek"):
        self.provider = provider

    def summarize(self, collected, knowledge_hits, date_key=None):
        date_key = date_key or datetime.utcnow().strftime("%Y-%m-%d")
        facts = []
        for item in collected.get("news", []):
            facts.append(f"新闻: {item.get('title')}")
        for item in collected.get("reports", []):
            facts.append(f"财报: {item.get('title')}")
        for hit in knowledge_hits:
            facts.append(f"本地知识: {hit.get('title')}")
        if not facts:
            facts.append("暂无可用分析输入")
        insight = build_insights(self.provider, facts[:10])
        return {
            "date": date_key,
            "provider": self.provider,
            "headline": insight["headline"],
            "highlights": insight["highlights"],
        }

    def recommend(self, analysis):
        suggestions = []
        for highlight in analysis.get("highlights", []):
            suggestions.append(f"关注 {highlight}")
        if not suggestions:
            suggestions.append("暂无推荐")
        return suggestions[:5]
