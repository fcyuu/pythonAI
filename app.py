import streamlit as st
from tools.blog_writer import write_blog
from tools.email_reply import suggest_email_reply
from tools.summarizer import summarize_text
from tools.sns_post import generate_sns_post
from tools.proofreader import proofread_text
from tools.title_generator import generate_titles

st.set_page_config(
    page_title="AI Writing Studio",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .tool-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    .result-area {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1.5rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        width: 100%;
    }
    .stButton > button:hover {
        opacity: 0.9;
    }
    div[data-testid="stSidebar"] {
        background: #1a1a2e;
    }
    div[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

TOOLS = {
    "📝 ブログ記事執筆": "blog",
    "📧 メール返信提案": "email",
    "📋 文章要約": "summarize",
    "📱 SNS投稿文生成": "sns",
    "🔍 文章校正・改善": "proofread",
    "💡 タイトル・キャッチコピー": "title",
}

with st.sidebar:
    st.markdown("## ✍️ AI Writing Studio")
    st.markdown("---")
    st.markdown("**ツールを選択**")
    selected_label = st.radio(
        label="tool_selector",
        options=list(TOOLS.keys()),
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("**APIキー設定**")
    api_key_input = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIza...",
        help=".env ファイルに GEMINI_API_KEY を設定するか、ここに入力してください。",
    )
    if api_key_input:
        import os
        os.environ["GEMINI_API_KEY"] = api_key_input
        st.success("APIキーを設定しました", icon="✅")
    st.markdown("---")
    st.caption("Powered by Google Gemini")

selected_tool = TOOLS[selected_label]

st.markdown(f'<p class="main-title">{selected_label}</p>', unsafe_allow_html=True)

if selected_tool == "blog":
    st.markdown('<p class="sub-title">テーマを入力するだけで、構成付きのブログ記事を自動生成します。</p>', unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1])
    with col1:
        topic = st.text_area("記事のテーマ・概要 *", placeholder="例: 初心者向けPythonプログラミング入門", height=100, max_chars=500)
        keywords = st.text_input("含めたいキーワード（任意）", placeholder="例: 機械学習, データサイエンス, 初心者", max_chars=200)
    with col2:
        tone = st.selectbox("文体・トーン", ["わかりやすく・丁寧に", "プロフェッショナル", "カジュアル・親しみやすく", "情熱的・エネルギッシュ", "学術的・論文調"])
        length = st.selectbox("記事の長さ", ["短め (500字)", "普通 (1000字)", "長め (2000字)"])

    if st.button("記事を生成する"):
        if not topic.strip():
            st.warning("テーマを入力してください。")
        else:
            with st.spinner("記事を執筆中..."):
                try:
                    result = write_blog(topic, tone, length, keywords)
                    st.markdown("### 生成結果")
                    st.markdown(result)
                    st.download_button("Markdownでダウンロード", result, file_name="blog_article.md", mime="text/markdown")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")

elif selected_tool == "email":
    st.markdown('<p class="sub-title">受け取ったメールを貼り付けると、3パターンの返信文を提案します。</p>', unsafe_allow_html=True)
    original_email = st.text_area("受信メール本文 *", placeholder="返信したいメールの内容をここに貼り付けてください...", height=200, max_chars=5000)
    col1, col2 = st.columns(2)
    with col1:
        reply_tone = st.selectbox("返信のトーン", ["丁寧・ビジネスライク", "フレンドリー・カジュアル", "簡潔・要点のみ", "謝罪・お詫び", "断り・辞退"])
    with col2:
        points = st.text_input("返信で伝えたい要点（任意）", placeholder="例: 来週の会議に参加できる、見積もりを送る")

    if st.button("返信文を提案する"):
        if not original_email.strip():
            st.warning("メール本文を入力してください。")
        else:
            with st.spinner("返信文を生成中..."):
                try:
                    result = suggest_email_reply(original_email, reply_tone, points)
                    st.markdown("### 返信文の提案")
                    st.markdown(result)
                    st.download_button("テキストでダウンロード", result, file_name="email_reply.txt", mime="text/plain")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")

elif selected_tool == "summarize":
    st.markdown('<p class="sub-title">長い文章を貼り付けると、指定したスタイルで要約します。</p>', unsafe_allow_html=True)
    text = st.text_area("要約したい文章 *", placeholder="要約したい文章をここに貼り付けてください...", height=250, max_chars=8000)
    col1, col2 = st.columns(2)
    with col1:
        style = st.selectbox("要約スタイル", ["箇条書き", "段落形式", "一言要約 + 詳細"])
    with col2:
        ratio = st.selectbox("要約の長さ", ["超コンパクト (10%)", "短め (25%)", "普通 (50%)"])

    if st.button("要約する"):
        if not text.strip():
            st.warning("文章を入力してください。")
        else:
            with st.spinner("要約中..."):
                try:
                    result = summarize_text(text, style, ratio)
                    st.markdown("### 要約結果")
                    col_orig, col_sum = st.columns(2)
                    with col_orig:
                        st.metric("元の文字数", f"{len(text)} 字")
                    with col_sum:
                        st.metric("要約後の文字数", f"{len(result)} 字")
                    st.markdown(result)
                    st.download_button("テキストでダウンロード", result, file_name="summary.txt", mime="text/plain")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")

elif selected_tool == "sns":
    st.markdown('<p class="sub-title">テーマを入力すると、各SNSに最適化された投稿文を3パターン生成します。</p>', unsafe_allow_html=True)
    topic = st.text_area("投稿のテーマ・内容 *", placeholder="例: 新商品のコーヒーを発売しました。有機栽培で香り豊か。", height=120, max_chars=500)
    col1, col2, col3 = st.columns(3)
    with col1:
        platform = st.selectbox("プラットフォーム", ["Twitter / X", "Instagram", "LinkedIn", "Facebook", "Threads"])
    with col2:
        tone = st.selectbox("トーン", ["親しみやすく", "プロフェッショナル", "ユーモラス", "感動的・共感重視", "情報発信・教育的"])
    with col3:
        include_hashtags = st.checkbox("ハッシュタグを含める", value=True)

    if st.button("投稿文を生成する"):
        if not topic.strip():
            st.warning("テーマを入力してください。")
        else:
            with st.spinner("投稿文を生成中..."):
                try:
                    result = generate_sns_post(topic, platform, tone, include_hashtags)
                    st.markdown(f"### {platform} 投稿文の提案")
                    st.markdown(result)
                    st.download_button("テキストでダウンロード", result, file_name="sns_posts.txt", mime="text/plain")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")

elif selected_tool == "proofread":
    st.markdown('<p class="sub-title">文章の誤字脱字チェックから、プロ品質への格上げまで対応します。</p>', unsafe_allow_html=True)
    text = st.text_area("校正・改善したい文章 *", placeholder="校正したい文章をここに貼り付けてください...", height=250, max_chars=8000)
    mode = st.radio(
        "校正モード",
        ["誤字脱字チェック", "文体統一", "読みやすさ改善", "プロ品質へ格上げ"],
        horizontal=True,
    )

    if st.button("校正・改善する"):
        if not text.strip():
            st.warning("文章を入力してください。")
        else:
            with st.spinner("校正中..."):
                try:
                    result = proofread_text(text, mode)
                    st.markdown("### 校正・改善結果")
                    st.markdown(result)
                    st.download_button("テキストでダウンロード", result, file_name="proofread_result.txt", mime="text/plain")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")

elif selected_tool == "title":
    st.markdown('<p class="sub-title">コンテンツの内容を入力すると、クリック率・反応率が高いタイトルを提案します。</p>', unsafe_allow_html=True)
    content = st.text_area("コンテンツの内容・テーマ *", placeholder="例: 在宅ワークの生産性を上げるための時間管理テクニックについての記事", height=150, max_chars=1000)
    col1, col2 = st.columns(2)
    with col1:
        content_type = st.selectbox(
            "コンテンツの種類",
            ["ブログ記事", "YouTube動画", "SNS投稿", "メルマガ", "プレスリリース", "キャッチコピー"],
        )
    with col2:
        count = st.slider("生成する数", min_value=3, max_value=10, value=5)

    if st.button("タイトルを生成する"):
        if not content.strip():
            st.warning("コンテンツの内容を入力してください。")
        else:
            with st.spinner("タイトルを生成中..."):
                try:
                    result = generate_titles(content, content_type, count)
                    st.markdown("### タイトル候補")
                    st.markdown(result)
                    st.download_button("テキストでダウンロード", result, file_name="titles.txt", mime="text/plain")
                except Exception as e:
                    st.error("エラーが発生しました。しばらく待ってから再試行してください。")
