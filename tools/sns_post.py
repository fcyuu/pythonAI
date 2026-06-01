from .gemini_client import generate

def generate_sns_post(topic: str, platform: str, tone: str, include_hashtags: bool) -> str:
    platform_rules = {
        "Twitter / X": "140文字以内（日本語）。短く、インパクト重視。",
        "Instagram": "150〜300文字。感情的・視覚的な表現を使う。改行を活用。",
        "LinkedIn": "200〜400文字。プロフェッショナルで知識を伝える内容。",
        "Facebook": "100〜250文字。親しみやすく、シェアしたくなる内容。",
        "Threads": "200文字以内。カジュアルで会話的なトーン。",
    }
    rule = platform_rules.get(platform, "200文字以内。")
    hashtag_inst = "最後に関連するハッシュタグを5〜8個追加してください。" if include_hashtags else "ハッシュタグは不要です。"

    prompt = f"""あなたはSNSマーケティングの専門家です。以下の条件で{platform}用の投稿文を3パターン作成してください。

---条件開始---
【投稿テーマ】{topic}
【プラットフォームルール】{rule}
【トーン】{tone}
【ハッシュタグ】{hashtag_inst}
---条件終了---

**パターン1**
[1つ目の投稿文]

**パターン2**
[2つ目の投稿文]

**パターン3**
[3つ目の投稿文]

各パターンは独立した完成形で出力してください。"""

    return generate(prompt)
