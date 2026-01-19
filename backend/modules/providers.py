def provider_catalog():
    return {
        "deepseek": {"name": "DeepSeek", "mode": "analysis"},
        "chatgpt": {"name": "ChatGPT", "mode": "analysis"},
        "gemini": {"name": "Gemini", "mode": "analysis"},
        "glm4.7": {"name": "GLM4.7", "mode": "analysis"},
        "minimax": {"name": "MiniMax", "mode": "analysis"},
    }


def build_insights(provider, facts):
    name = provider_catalog().get(provider, {"name": provider}).get("name")
    headline = f"{name} 智能分析简报"
    lines = []
    for item in facts:
        lines.append(f"{item}")
    return {"headline": headline, "highlights": lines}
