from .gemini_client import generate

def write_blog(topic: str, tone: str, length: str, keywords: str) -> str:
    length_map = {"短め (500字)": "500文字程度", "普通 (1000字)": "1000文字程度", "長め (2000字)": "2000文字程度"}
    word_count = length_map.get(length, "1000文字程度")

    keywords_text = f"\n・必ず以下のキーワードを自然に含めること: {keywords}" if keywords.strip() else ""

    prompt = f"""あなたはプロのブログライターです。以下の条件でブログ記事を執筆してください。

---条件開始---
【テーマ】{topic}
【トーン】{tone}
【文字数】{word_count}{keywords_text}
---条件終了---

記事の構成:
- 魅力的なタイトル（H1）
- 導入文（読者を引き込む書き出し）
- 本文（H2見出しで3〜5セクションに分ける）
- まとめ

Markdownで出力してください。"""

    return generate(prompt)
