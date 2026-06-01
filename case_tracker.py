import streamlit as st
import sqlite3
import pandas as pd
import altair as alt
from datetime import date, datetime

DB_PATH = "cases.db"

PHASES = ["未着手", "フェーズ1", "フェーズ2", "フェーズ3", "成立"]

PHASE_COLOR = {
    "未着手": "#BDBDBD",
    "フェーズ1": "#FFB300",
    "フェーズ2": "#FF8F00",
    "フェーズ3": "#E65100",
    "成立": "#2E7D32",
}

PHASE_BADGE = {
    "未着手": "⬜ 未着手",
    "フェーズ1": "🟡 フェーズ1",
    "フェーズ2": "🟠 フェーズ2",
    "フェーズ3": "🔶 フェーズ3",
    "成立": "🟢 成立",
}

GLOBAL_CSS = """<style>
[data-testid="stAppViewContainer"] > .main { background-color: #FFF8F4; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="metric-container"] {
    background: white; border-radius: 12px; padding: 20px;
    box-shadow: 0 2px 10px rgba(230,81,0,0.08); border: 1px solid #FFE0B2;
}
[data-testid="stMetricValue"] { font-size: 30px !important; font-weight: 700 !important; color: #E65100 !important; }
[data-testid="stMetricLabel"] { font-size: 12px !important; color: #888 !important; font-weight: 500 !important; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; background: #FFE0B2 !important; border-radius: 10px; padding: 4px; }
.stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 8px 18px; font-weight: 500; }
.stTabs [aria-selected="true"] { background: white !important; color: #E65100 !important; }
[data-testid="stButton"] > button { border-radius: 8px; font-weight: 500; }
h1 { color: #BF360C !important; letter-spacing: -0.5px; }
h2, h3 { color: #E65100 !important; }
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 12px !important;
    box-shadow: 0 1px 5px rgba(230,81,0,0.07) !important;
    border-color: #FFE0B2 !important;
}
[data-testid="stTextInput"] input { border-radius: 8px; border-color: #FFCC80; }
[data-testid="stExpander"] { border-color: #FFE0B2 !important; border-radius: 10px !important; }
</style>"""

KANBAN_CSS = """<style>
.kanban-col-header {
    padding: 10px 14px; border-radius: 10px; margin-bottom: 14px;
    font-weight: 700; font-size: 15px; color: white;
    display: flex; justify-content: space-between; align-items: center;
}
.kanban-col-header .count-badge {
    background: rgba(255,255,255,0.30); border-radius: 12px;
    padding: 2px 10px; font-size: 12px; font-weight: 600;
}
.kcard {
    background: #ffffff; border-radius: 10px; padding: 10px 12px 6px;
    margin-bottom: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.09); border-left: 5px solid;
}
.kcard-num  { font-weight: 700; font-size: 14px; color: #1a1a2e; }
.kcard-name { font-size: 12px; color: #555; margin: 3px 0 6px;
              white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kcard-meta { font-size: 11px; color: #999; line-height: 1.7; }
</style>"""


# ── DB ──────────────────────────────────────────────────────────────────────

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_number TEXT NOT NULL,
                case_name TEXT,
                phase TEXT NOT NULL DEFAULT '未着手',
                assignee TEXT,
                received_date TEXT,
                start_date TEXT,
                expected_date TEXT,
                memo TEXT,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)


def load_cases() -> pd.DataFrame:
    with get_conn() as conn:
        df = pd.read_sql("SELECT * FROM cases ORDER BY received_date DESC, id DESC", conn)
    return df


def insert_case(data: dict):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO cases (case_number, case_name, phase, assignee,
               received_date, start_date, expected_date, memo)
               VALUES (:case_number, :case_name, :phase, :assignee,
               :received_date, :start_date, :expected_date, :memo)""",
            data,
        )


def update_case(case_id: int, data: dict):
    data["id"] = case_id
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        conn.execute(
            """UPDATE cases SET case_number=:case_number, case_name=:case_name,
               phase=:phase, assignee=:assignee, received_date=:received_date,
               start_date=:start_date, expected_date=:expected_date, memo=:memo,
               updated_at=:updated_at WHERE id=:id""",
            data,
        )


def update_phase(case_id: int, new_phase: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE cases SET phase=?, updated_at=datetime('now','localtime') WHERE id=?",
            (new_phase, case_id),
        )


def delete_case(case_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM cases WHERE id=?", (case_id,))


# ── Charts ──────────────────────────────────────────────────────────────────

def render_phase_chart(df: pd.DataFrame):
    counts = pd.DataFrame({
        "フェーズ": PHASES,
        "件数": [len(df[df["phase"] == p]) for p in PHASES],
    })
    chart = (
        alt.Chart(counts)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("フェーズ:N", sort=PHASES, axis=alt.Axis(labelAngle=0, title=None)),
            y=alt.Y("件数:Q", axis=alt.Axis(tickMinStep=1, title=None)),
            color=alt.Color(
                "フェーズ:N",
                scale=alt.Scale(domain=PHASES, range=[PHASE_COLOR[p] for p in PHASES]),
                legend=None,
            ),
            tooltip=["フェーズ", "件数"],
        )
        .properties(height=220)
        .configure_view(strokeWidth=0)
        .configure_axis(grid=False)
    )
    st.altair_chart(chart, width="stretch")


def render_daily_chart(df: pd.DataFrame):
    if df.empty:
        st.caption("データがありません")
        return
    daily = (
        df[df["received_date"].notna() & (df["received_date"] != "")]
        .groupby("received_date")
        .size()
        .reset_index(name="件数")
    )
    if daily.empty:
        st.caption("受付日が登録されていません")
        return
    daily["received_date"] = pd.to_datetime(daily["received_date"])
    daily = daily.sort_values("received_date").tail(30)
    chart = (
        alt.Chart(daily)
        .mark_area(opacity=0.25, color="#E65100", line={"color": "#E65100", "strokeWidth": 2})
        .encode(
            x=alt.X("received_date:T", title=None, axis=alt.Axis(format="%m/%d")),
            y=alt.Y("件数:Q", axis=alt.Axis(tickMinStep=1, title=None)),
            tooltip=[alt.Tooltip("received_date:T", title="日付", format="%Y-%m-%d"), "件数"],
        )
        .properties(height=200)
        .configure_view(strokeWidth=0)
        .configure_axis(grid=False)
    )
    st.altair_chart(chart, width="stretch")


# ── Dashboard ────────────────────────────────────────────────────────────────

def render_dashboard(df: pd.DataFrame, search: str = ""):
    cols = st.columns(len(PHASES))
    for col, phase in zip(cols, PHASES):
        count = len(df[df["phase"] == phase]) if not df.empty else 0
        col.metric(PHASE_BADGE[phase], count)

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("フェーズ別 件数")
        render_phase_chart(df)
    with c2:
        st.subheader("日別 受付件数（直近30日）")
        render_daily_chart(df)

    st.divider()
    st.subheader("最近の更新")

    if df.empty:
        st.info("登録された案件がありません。")
        return

    recent = df.copy()
    if search:
        recent = recent[recent["case_number"].str.contains(search, na=False)]
    recent = recent.head(20)
    recent["フェーズ"] = recent["phase"].map(PHASE_BADGE)
    display = recent[["case_number", "case_name", "フェーズ", "assignee", "received_date", "updated_at"]].copy()
    display.columns = ["案件番号", "案件名", "フェーズ", "担当者", "受付日", "最終更新"]
    st.dataframe(display, width="stretch", hide_index=True)
    st.caption(f"{len(display)} 件表示")


# ── Kanban ───────────────────────────────────────────────────────────────────

def render_kanban_card(row: pd.Series, phase_idx: int):
    color = PHASE_COLOR[PHASES[phase_idx]]
    name = (row["case_name"] or "")[:28]
    assignee = row["assignee"] or "―"
    recv = row["received_date"] or "―"

    st.markdown(
        f"""<div class="kcard" style="border-left-color:{color}">
            <div class="kcard-num">{row['case_number']}</div>
            <div class="kcard-name">{name}</div>
            <div class="kcard-meta">👤 {assignee}&nbsp;&nbsp;📅 {recv}</div>
        </div>""",
        unsafe_allow_html=True,
    )

    has_prev = phase_idx > 0
    has_next = phase_idx < len(PHASES) - 1

    if has_prev and has_next:
        b1, b2 = st.columns(2)
        if b1.button("◀", key=f"back_{row['id']}", help=f"{PHASES[phase_idx-1]}へ"):
            update_phase(int(row["id"]), PHASES[phase_idx - 1])
            st.rerun()
        if b2.button("▶", key=f"fwd_{row['id']}", help=f"{PHASES[phase_idx+1]}へ", type="primary"):
            update_phase(int(row["id"]), PHASES[phase_idx + 1])
            st.rerun()
    elif has_prev:
        if st.button("◀ 戻す", key=f"back_{row['id']}", help=f"{PHASES[phase_idx-1]}へ"):
            update_phase(int(row["id"]), PHASES[phase_idx - 1])
            st.rerun()
    elif has_next:
        if st.button("▶ 進める", key=f"fwd_{row['id']}", help=f"{PHASES[phase_idx+1]}へ", type="primary"):
            update_phase(int(row["id"]), PHASES[phase_idx + 1])
            st.rerun()


def render_kanban(df: pd.DataFrame, search: str = ""):
    st.markdown(KANBAN_CSS, unsafe_allow_html=True)

    filtered = df
    if search and not df.empty:
        filtered = df[df["case_number"].str.contains(search, na=False)]

    cols = st.columns(len(PHASES))
    for col_idx, (col, phase) in enumerate(zip(cols, PHASES)):
        phase_df = filtered[filtered["phase"] == phase] if not filtered.empty else pd.DataFrame()
        count = len(phase_df)
        color = PHASE_COLOR[phase]

        with col:
            st.markdown(
                f'<div class="kanban-col-header" style="background:{color}">'
                f'{phase}<span class="count-badge">{count}</span></div>',
                unsafe_allow_html=True,
            )
            with st.container(height=580):
                if phase_df.empty:
                    st.markdown(
                        '<p style="color:#ccc;text-align:center;padding:24px 0;font-size:13px">案件なし</p>',
                        unsafe_allow_html=True,
                    )
                else:
                    for _, row in phase_df.iterrows():
                        render_kanban_card(row, col_idx)


# ── List ─────────────────────────────────────────────────────────────────────

def render_list(df: pd.DataFrame):
    st.subheader("案件一覧")

    with st.expander("絞り込み", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        filter_phase = fc1.multiselect("フェーズ", PHASES, default=PHASES)
        filter_assignee = fc2.text_input("担当者（部分一致）")
        filter_keyword = fc3.text_input("案件番号 / 案件名（部分一致）")

    if df.empty:
        st.info("案件がありません。")
        return

    filtered = df[df["phase"].isin(filter_phase)]
    if filter_assignee:
        filtered = filtered[filtered["assignee"].str.contains(filter_assignee, na=False)]
    if filter_keyword:
        filtered = filtered[
            filtered["case_number"].str.contains(filter_keyword, na=False)
            | filtered["case_name"].str.contains(filter_keyword, na=False)
        ]

    st.caption(f"{len(filtered)} 件")

    if "edit_id" not in st.session_state:
        st.session_state.edit_id = None

    for _, row in filtered.iterrows():
        with st.container(border=True):
            h1, h2, h3, h4 = st.columns([3, 2, 2, 1])
            h1.markdown(f"**{row['case_number']}**　{row['case_name'] or ''}")
            color = PHASE_COLOR.get(row["phase"], "#888")
            h2.markdown(
                f"<span style='background:{color};color:white;padding:2px 10px;"
                f"border-radius:12px;font-size:13px'>{row['phase']}</span>",
                unsafe_allow_html=True,
            )
            h3.caption(f"担当: {row['assignee'] or '―'}　受付: {row['received_date'] or '―'}")
            if h4.button("編集", key=f"edit_{row['id']}"):
                st.session_state.edit_id = int(row["id"])
                st.rerun()

            if st.session_state.edit_id == int(row["id"]):
                st.markdown("---")
                result = case_form(default=row.to_dict(), form_key=f"edit_form_{row['id']}")
                if result:
                    update_case(int(row["id"]), result)
                    st.session_state.edit_id = None
                    st.success("更新しました。")
                    st.rerun()
                dc1, dc2 = st.columns([6, 1])
                if dc2.button("削除", key=f"del_{row['id']}", type="secondary"):
                    delete_case(int(row["id"]))
                    st.session_state.edit_id = None
                    st.rerun()


# ── Form ─────────────────────────────────────────────────────────────────────

def case_form(default: dict | None = None, form_key: str = "case_form") -> dict | None:
    d = default or {}
    with st.form(form_key, clear_on_submit=True):
        c1, c2 = st.columns(2)
        case_number = c1.text_input("案件番号 *", value=d.get("case_number", ""))
        case_name = c2.text_input("案件名", value=d.get("case_name", ""))

        c3, c4 = st.columns(2)
        phase_idx = PHASES.index(d["phase"]) if d.get("phase") in PHASES else 0
        phase = c3.selectbox("フェーズ", PHASES, index=phase_idx)
        assignee = c4.text_input("担当者名", value=d.get("assignee", ""))

        c5, c6, c7 = st.columns(3)
        received_date = c5.date_input(
            "受付日",
            value=date.fromisoformat(d["received_date"]) if d.get("received_date") else date.today(),
        )
        start_date_val = date.fromisoformat(d["start_date"]) if d.get("start_date") else None
        start_date = c6.date_input("着手日", value=start_date_val)
        expected_date_val = date.fromisoformat(d["expected_date"]) if d.get("expected_date") else None
        expected_date = c7.date_input("完了予定日", value=expected_date_val)

        memo = st.text_area("メモ", value=d.get("memo", ""), height=80)

        submitted = st.form_submit_button("保存", width="stretch", type="primary")

    if submitted:
        if not case_number.strip():
            st.warning("案件番号は必須です。")
            return None
        return {
            "case_number": case_number.strip(),
            "case_name": case_name.strip(),
            "phase": phase,
            "assignee": assignee.strip(),
            "received_date": str(received_date),
            "start_date": str(start_date) if start_date else "",
            "expected_date": str(expected_date) if expected_date else "",
            "memo": memo.strip(),
        }
    return None


def render_register():
    st.subheader("案件登録")
    result = case_form()
    if result:
        insert_case(result)
        st.success(f"案件 {result['case_number']} を登録しました。")


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    st.set_page_config(page_title="案件管理", page_icon="📋", layout="wide")
    init_db()
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

    st.title("📋 案件管理システム")

    tab1, tab2, tab3, tab4 = st.tabs(["📊 ダッシュボード", "🗂️ カンバン", "📝 案件一覧", "➕ 案件登録"])

    df = load_cases()

    with tab1:
        r1, r2 = st.columns([5, 1])
        search_dash = r1.text_input("🔍 案件番号で絞り込み", key="search_dash", placeholder="例: A-001")
        if r2.button("🔄 更新", key="refresh_dash"):
            st.rerun()
        render_dashboard(df, search=search_dash)

    with tab2:
        r1, r2 = st.columns([5, 1])
        search_kanban = r1.text_input("🔍 案件番号で絞り込み", key="search_kanban", placeholder="例: A-001")
        if r2.button("🔄 更新", key="refresh_kanban"):
            st.rerun()
        render_kanban(df, search=search_kanban)

    with tab3:
        if st.button("🔄 更新", key="refresh_list"):
            st.rerun()
        render_list(df)

    with tab4:
        render_register()


if __name__ == "__main__":
    main()
