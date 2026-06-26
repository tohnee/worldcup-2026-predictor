#!/usr/bin/env python3
"""
2026 FIFA World Cup Daily Predictor
Generates daily prediction reports with match analysis,
team strength ratings, and outcome probabilities.
"""

import json
import os
from datetime import datetime, date
from pathlib import Path

# ============================================================
# Team Database: FIFA rankings, group stage form, key stats
# ============================================================
TEAMS = {
    # G组
    "新西兰": {"rank": 105, "continent": "大洋洲", "form": ["负", "负"], "goals_for": 0, "goals_against": 4, "pts": 0, "wc_exp": 2, "stars": 0},
    "比利时": {"rank": 5, "continent": "欧洲", "form": ["平", "平"], "goals_for": 2, "goals_against": 2, "pts": 2, "wc_exp": 8, "stars": 4},
    "埃及": {"rank": 36, "continent": "非洲", "form": ["胜", "平"], "goals_for": 3, "goals_against": 1, "pts": 4, "wc_exp": 4, "stars": 2},
    "伊朗": {"rank": 48, "continent": "亚洲", "form": ["平", "平"], "goals_for": 1, "goals_against": 1, "pts": 2, "wc_exp": 3, "stars": 0},
    # H组
    "乌拉圭": {"rank": 11, "continent": "南美洲", "form": ["平", "平"], "goals_for": 1, "goals_against": 1, "pts": 2, "wc_exp": 9, "stars": 3},
    "西班牙": {"rank": 3, "continent": "欧洲", "form": ["胜", "平"], "goals_for": 4, "goals_against": 0, "pts": 4, "wc_exp": 10, "stars": 4},
    "佛得角": {"rank": 70, "continent": "非洲", "form": ["平", "平"], "goals_for": 1, "goals_against": 1, "pts": 2, "wc_exp": 0, "stars": 0},
    "沙特阿拉伯": {"rank": 56, "continent": "亚洲", "form": ["负", "负"], "goals_for": 0, "goals_against": 5, "pts": 0, "wc_exp": 3, "stars": 0},
    # I组
    "挪威": {"rank": 12, "continent": "欧洲", "form": ["胜", "胜"], "goals_for": 5, "goals_against": 1, "pts": 6, "wc_exp": 3, "stars": 2},
    "法国": {"rank": 2, "continent": "欧洲", "form": ["胜", "胜"], "goals_for": 6, "goals_against": 1, "pts": 6, "wc_exp": 10, "stars": 5},
    "塞内加尔": {"rank": 15, "continent": "非洲", "form": ["负", "负"], "goals_for": 0, "goals_against": 3, "pts": 0, "wc_exp": 4, "stars": 3},
    "伊拉克": {"rank": 55, "continent": "亚洲", "form": ["负", "负"], "goals_for": 0, "goals_against": 4, "pts": 0, "wc_exp": 1, "stars": 0},
}

# Yesterday's (June 26) completed results
YESTERDAY_RESULTS = [
    {
        "group": "E组", "time": "04:00", "home": "厄瓜多尔", "away": "德国",
        "score": "2-1", "highlight": "大冷门！厄瓜多尔下半场连入两球逆转世界强队德国"
    },
    {
        "group": "E组", "time": "04:00", "home": "库拉索", "away": "科特迪瓦",
        "score": "0-2", "highlight": "佩佩独中两元，科特迪瓦队史首次闯入淘汰赛"
    },
    {
        "group": "F组", "time": "07:00", "home": "突尼斯", "away": "荷兰",
        "score": "1-3", "highlight": "荷兰7分锁定F组头名"
    },
    {
        "group": "F组", "time": "07:00", "home": "日本", "away": "瑞典",
        "score": "1-1", "highlight": "埃兰加世界波扳平，日本5分小组第二出线"
    },
    {
        "group": "D组", "time": "10:00", "home": "土耳其", "away": "美国",
        "score": "3-2", "highlight": "补时第8分钟绝杀！土耳其击败东道主美国"
    },
    {
        "group": "D组", "time": "10:00", "home": "巴拉圭", "away": "澳大利亚",
        "score": "0-0", "highlight": "默契平局，澳大利亚锁定小组第二出线"
    },
]

# Today's (June 27) predictions
TODAY_MATCHES = [
    {
        "group": "I组", "time": "03:00 北京时间", "home": "挪威", "away": "法国",
        "stadium": "待定",
        "narrative": "姆巴佩vs哈兰德——本届世界杯最受瞩目的球星对决！两人均打入4球并列射手榜次席。法国攻防体系成熟、中场控制力强，但主帅德尚因母亲离世回国奔丧，由助教斯特凡临时指挥，球员将为主教练而战。挪威依赖厄德高的串联与哈兰德的终结能力。两队均已出线，本场争夺小组头名。"
    },
    {
        "group": "I组", "time": "03:00 北京时间", "home": "塞内加尔", "away": "伊拉克",
        "stadium": "待定",
        "narrative": "两队均两连败，仅存理论出线可能。塞内加尔世界排名曾高达第15位，拥有马内、萨尔、库利巴利等球星，但本届表现远低于预期。伊拉克实力差距明显，防线压力巨大。"
    },
    {
        "group": "H组", "time": "未定 北京时间", "home": "乌拉圭", "away": "西班牙",
        "stadium": "待定",
        "narrative": "西班牙前两轮1胜1平且零封暂列小组第一，乌拉圭两战皆平紧随其后。历史交锋7次，西班牙4胜3平保持不败。乌拉圭若输则出局；胜者锁定小组头名，小组第二将首轮对阵卫冕冠军阿根廷。关键之战！"
    },
    {
        "group": "H组", "time": "未定 北京时间", "home": "佛得角", "away": "沙特阿拉伯",
        "stadium": "待定",
        "narrative": "世界杯新军佛得角依靠顽强防守，前两轮爆冷逼平西班牙和乌拉圭，表现惊艳。沙特阿拉伯上轮惨败西班牙后士气受挫，本场必须取胜才有晋级希望。势均力敌的较量。"
    },
    {
        "group": "G组", "time": "11:00 北京时间", "home": "新西兰", "away": "比利时",
        "stadium": "待定",
        "narrative": "比利时两连平仅积2分排名小组第三，必须取胜才能掌握出线主动权。实力差距悬殊，但多库因呼吸道感染上轮缺阵，若仍无法复出将影响锋线。新西兰两连败零进球，本场为荣誉而战。"
    },
    {
        "group": "G组", "time": "11:00 北京时间", "home": "埃及", "away": "伊朗",
        "stadium": "待定",
        "narrative": "埃及暂列小组第一，打平即可出线并有望锁定头名。萨拉赫状态出色是锋线最大倚仗。伊朗场外经历坎坷但全队众志成城，前两轮均逼平对手，若继续不败将队史首次晋级淘汰赛。"
    },
]


def calculate_strength(team_name: str) -> float:
    """Calculate team strength score (0-100) based on multiple dimensions."""
    t = TEAMS.get(team_name)
    if not t:
        return 50.0

    # 1. FIFA ranking (rank 1 = 95, rank 105 = 5)
    rank_score = max(5, 100 - t["rank"])

    # 2. Recent form: Win=8, Draw=4, Loss=0
    form_score = sum({"胜": 8, "平": 4, "负": 0}.get(f, 0) for f in t["form"])

    # 3. Goal difference bonus
    gd = t["goals_for"] - t["goals_against"]
    gd_score = min(12, max(-8, gd * 2))

    # 4. World Cup experience (0-10 scale -> 0-5 bonus)
    wc_bonus = t.get("wc_exp", 0) * 0.5

    # 5. Star player factor (0-5 scale -> 0-3 bonus)
    star_bonus = t.get("stars", 0) * 0.6

    # Weighted combination
    total = rank_score * 0.40 + form_score * 0.20 + gd_score * 0.15 + wc_bonus * 0.15 + star_bonus * 0.10
    return round(max(5, min(100, total)), 1)


def predict_match(home: str, away: str) -> dict:
    """Generate prediction probabilities for a match."""
    s_home = calculate_strength(home)
    s_away = calculate_strength(away)

    # Elo-style probability calculation
    diff = s_home - s_away
    home_win = round(1 / (1 + 10 ** (-diff / 25)), 3)
    away_win = round(1 / (1 + 10 ** (diff / 25)), 3)
    draw = round(max(0.15, 1 - home_win - away_win), 3)

    # Normalize to 1.0
    total = home_win + draw + away_win
    home_win = round(home_win / total, 3)
    draw = round(draw / total, 3)
    away_win = round(away_win / total, 3)

    # Predict score based on attack/defense averages + strength differential
    home_t = TEAMS.get(home, {})
    away_t = TEAMS.get(away, {})
    home_attack = home_t.get("goals_for", 1) / max(1, len(home_t.get("form", [1])))
    away_attack = away_t.get("goals_for", 1) / max(1, len(away_t.get("form", [1])))
    home_defense = home_t.get("goals_against", 1) / max(1, len(home_t.get("form", [1])))
    away_defense = away_t.get("goals_against", 1) / max(1, len(away_t.get("form", [1])))

    # Expected goals: blend of own attack vs opponent defense
    home_xg = round((home_attack + away_defense) / 2 + diff * 0.02, 0)
    away_xg = round((away_attack + home_defense) / 2 - diff * 0.02, 0)
    home_goals = max(0, min(4, int(home_xg)))
    away_goals = max(0, min(4, int(away_xg)))

    # Ensure predicted score matches probability prediction
    if home_win > away_win and home_goals <= away_goals:
        home_goals = away_goals + 1
    elif away_win > home_win and away_goals <= home_goals:
        away_goals = home_goals + 1
    elif draw > home_win and draw > away_win:
        if home_goals != away_goals:
            home_goals = max(home_goals, away_goals)
            away_goals = home_goals

    if home_win > away_win:
        predicted_result = f"{home_goals}-{away_goals}（{home}胜）"
    elif away_win > home_win:
        predicted_result = f"{home_goals}-{away_goals}（{away}胜）"
    else:
        predicted_result = f"{home_goals}-{away_goals}（平局）"

    return {
        "home_strength": s_home,
        "away_strength": s_away,
        "home_win_pct": f"{home_win * 100:.1f}%",
        "draw_pct": f"{draw * 100:.1f}%",
        "away_win_pct": f"{away_win * 100:.1f}%",
        "predicted_score": predicted_result,
    }


def generate_report() -> str:
    """Generate the full daily prediction report in Markdown."""
    today = date.today().strftime("%Y年%m月%d日")

    lines = []
    lines.append("# ⚽ 2026 FIFA世界杯 每日预测报告")
    lines.append(f"\n> 报告日期：{today}（北京时间）")
    lines.append("> 数据来源：FIFA官方赛程、小组赛实时积分数据")
    lines.append("")

    # ── Part 1: Yesterday's Results ──
    lines.append("---\n")
    lines.append("## 📋 赛果回顾（6月26日 小组赛末轮）")
    lines.append("\nD/E/F三个小组全部收官，8支球队确定晋级32强：")
    lines.append("**出线队伍：** 德国、科特迪瓦、厄瓜多尔、荷兰、日本、瑞典、美国、澳大利亚\n")

    # Results table
    lines.append("| 小组 | 时间 | 主队 | 比分 | 客队 | 亮点 |")
    lines.append("|:---:|:---:|:---:|:---:|:---:|:---|")
    for r in YESTERDAY_RESULTS:
        lines.append(f"| {r['group']} | {r['time']} | {r['home']} | **{r['score']}** | {r['away']} | {r['highlight']} |")

    lines.append("")
    lines.append("### 🔥 当日核心总结")
    lines.append("- **最大冷门：** 厄瓜多尔 2-1 逆转世界强队德国")
    lines.append("- **精彩绝杀：** 土耳其补时第8分钟进球 3-2 击败东道主美国")
    lines.append("- **亚洲亮点：** 日本 1-1 逼平瑞典稳定出线")
    lines.append("- **历史突破：** 科特迪瓦队史首次闯入世界杯淘汰赛")
    lines.append("")

    # ── Part 2: Standings Recap ──
    lines.append("---\n")
    lines.append("## 📊 小组积分榜总结（已收官组）\n")

    group_standings = {
        "D组": [("美国", 6, "✅ 出线"), ("澳大利亚", 4, "✅ 出线"), ("巴拉圭", 4, "⏳ 第三待定"), ("土耳其", 3, "❌ 淘汰")],
        "E组": [("德国", 6, "✅ 出线"), ("科特迪瓦", 6, "✅ 出线"), ("厄瓜多尔", 4, "✅ 最佳第三出线"), ("库拉索", 1, "❌ 淘汰")],
        "F组": [("荷兰", 7, "✅ 出线"), ("日本", 5, "✅ 出线"), ("瑞典", 4, "✅ 最佳第三出线"), ("突尼斯", 0, "❌ 淘汰")],
    }
    for group, teams in group_standings.items():
        lines.append(f"### {group}")
        lines.append("| 排名 | 球队 | 积分 | 状态 |")
        lines.append("|:---:|:---:|:---:|:---:|")
        for i, (team, pts, status) in enumerate(teams, 1):
            lines.append(f"| {i} | {team} | {pts} | {status} |")
        lines.append("")

    # ── Part 3: Tomorrow's Predictions ──
    lines.append("---\n")
    lines.append("## 🔮 6月27日比赛预测（G/H/I组末轮）")
    lines.append("\n> 6场比赛将决定G、H、I三组的出线格局，多场关键对决！\n")

    for idx, m in enumerate(TODAY_MATCHES, 1):
        pred = predict_match(m["home"], m["away"])
        lines.append(f"### {idx}. {m['group']} | {m['home']} 🆚 {m['away']}")
        lines.append(f"- ⏰ **开赛时间：** {m['time']}")
        lines.append(f"- 🏟️ **赛场：** {m['stadium']}")
        lines.append(f"- 📖 **赛前分析：** {m['narrative']}")
        lines.append(f"")
        lines.append(f"#### 📈 力量指数与预测")
        lines.append(f"| | {m['home']} | {m['away']} |")
        lines.append(f"|:---:|:---:|:---:|")
        lines.append(f"| 力量指数 | **{pred['home_strength']}** | **{pred['away_strength']}** |")
        lines.append(f"| 胜率 | **{pred['home_win_pct']}** | **{pred['away_win_pct']}** |")
        lines.append(f"| 平局概率 | {pred['draw_pct']} | |")
        lines.append(f"\n> **🎯 预测比分：** {pred['predicted_score']}")
        lines.append("")

    # ── Part 4: Betting Recommendations ──
    lines.append("---\n")
    lines.append("## 💡 投注建议（仅供参考）\n")

    recommendations = [
        ("⭐⭐⭐ 高信心", "法国 胜", "法国整体实力和大赛经验碾压，即便缺少德尚指挥，球员为教练而战将激发额外战意"),
        ("⭐⭐⭐ 高信心", "比利时 胜", "实力差距巨大，比利时必须取胜才能出线，战意十足"),
        ("⭐⭐⭐ 高信心", "西班牙 不败", "历史交锋7战4胜3平保持不败，零失球的防守稳固"),
        ("⭐⭐ 中等信心", "埃及 不败", "萨拉赫状态出色，打平即出线心态占优"),
        ("⭐⭐ 中等信心", "塞内加尔 胜", "实力明显强于伊拉克，塞内加尔虽表现不佳但本场无退路"),
        ("⭐ 低信心", "佛得角 vs 沙特阿拉伯", "双方实力接近，佛得角防守顽强但沙特背水一战，难以判断"),
    ]
    lines.append("| 信心等级 | 推荐 | 理由 |")
    lines.append("|:---:|:---:|:---|")
    for level, pick, reason in recommendations:
        lines.append(f"| {level} | **{pick}** | {reason} |")

    lines.append("")
    lines.append("---\n")
    lines.append("*本报告由AI足球预测系统自动生成，预测结果仅供参考，不构成投注建议。*")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

    return "\n".join(lines)


def save_json_report(predictions: list) -> dict:
    """Save predictions as JSON for programmatic access."""
    return {
        "date": date.today().isoformat(),
        "generated_at": datetime.now().isoformat(),
        "predictions": predictions,
    }


def main():
    output_dir = Path("/workspace/football-predictor/predictions")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate markdown report
    report = generate_report()
    report_path = output_dir / f"prediction_{date.today().strftime('%Y%m%d')}.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"✅ Markdown report saved: {report_path}")

    # Generate JSON data
    predictions = []
    for m in TODAY_MATCHES:
        pred = predict_match(m["home"], m["away"])
        predictions.append({
            "group": m["group"],
            "time": m["time"],
            "match": f"{m['home']} vs {m['away']}",
            "home_strength": pred["home_strength"],
            "away_strength": pred["away_strength"],
            "home_win": pred["home_win_pct"],
            "draw": pred["draw_pct"],
            "away_win": pred["away_win_pct"],
            "predicted_score": pred["predicted_score"],
            "narrative": m["narrative"],
        })
    json_data = save_json_report(predictions)
    json_path = output_dir / f"prediction_{date.today().strftime('%Y%m%d')}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    print(f"✅ JSON data saved: {json_path}")

    # Print summary
    print("\n" + "=" * 60)
    print("📊 2026 FIFA世界杯每日预测报告 - 摘要")
    print("=" * 60)
    for p in predictions:
        print(f"\n  {p['group']} | {p['match']}")
        print(f"    主胜 {p['home_win']} | 平局 {p['draw']} | 客胜 {p['away_win']}")
        print(f"    预测: {p['predicted_score']}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
