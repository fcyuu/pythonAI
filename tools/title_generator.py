from .gemini_client import generate

def generate_titles(content: str, content_type: str, count: int) -> str:
    type_instructions = {
        "ブログ記事": "SEOを意識した、クリックしたくなるブログタイトル",
        "YouTube動画": "視聴回数が伸びる、サムネイルに合うYouTubeタイトル",
        "SNS投稿": "いいね・シェアが増えるSNSの冒頭フック",
        "メルマガ": "開封率が上がるメールの件名",
        "プレスリリース": "メディアに取り上げられやすいプレスリリースタイトル",
        "キャッチコピー": "商品・サービスの魅力を一言で伝えるキャッチコピー",
    }
    type_desc = type_instructions.get(content_type, "魅力的なタイトル")

    prompt = f"""あなたはコピーライティングの専門家です。以下の内容に対して{type_desc}を{count}個作成してください。

---コンテンツ内容・テーマ開始---
{content}
---コンテンツ内容・テーマ終了---

【出力形式】
各タイトルを番号付きリストで出力し、それぞれに一言コメント（なぜこのタイトルが効果的か）を添えてください。

例:
1. タイトル案
   → コメント

バリエーション豊かに、異なるアプローチで作成してください。"""

    return generate(prompt)
