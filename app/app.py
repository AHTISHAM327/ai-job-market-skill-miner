# P08 dashboard. Code written with AI help (Claude); every number comes from the team notebooks (see app/data/*.csv).
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AI Job-Market Skill Miner",
    page_icon=":material/analytics:",
    layout="wide",
)

DATA = Path(__file__).parent / "data"

NAMES = {
    "aws": "AWS", "gcp": "Google Cloud", "llm": "LLMs", "nlp": "NLP", "sql": "SQL",
    "nosql": "NoSQL", "etl": "ETL", "power bi": "Power BI", "pytorch": "PyTorch",
    "tensorflow": "TensorFlow", "generative ai": "Generative AI", "collaboration": "Teamwork",
    "experience": "Experience level", "work_type": "Work type", "remote": "Remote or not",
    "family_v1": "Job family", "family_v0": "Job family (M2 groups)",
}


def name(skill: str) -> str:
    return NAMES.get(skill, skill[:1].upper() + skill[1:])


def num(v) -> str:
    v = float(v)
    return f"{v:,.0f}" if v.is_integer() else f"{v:.3f}"


@st.cache_data
def read_csv(path: str, changed: float) -> pd.DataFrame:
    return pd.read_csv(path)


def read(file: str):
    path = DATA / file
    return read_csv(str(path), path.stat().st_mtime) if path.exists() else None


def need(file: str) -> pd.DataFrame:
    df = read(file)
    if df is None:
        st.error(f"Missing data file: app/data/{file}")
        st.stop()
    return df


def newest(v1: str, v0: str):
    df = read(v1)
    return (df, True) if df is not None else (need(v0), False)


def check(df: pd.DataFrame, label: str):
    row = df[df["check"] == label]
    return None if row.empty else row.iloc[0]


rules = need("rules_top_v0.csv")
skills = need("skills_top_v0.csv")
groups = need("skill_groups_v0.csv")
bands = need("salary_bands_v0.csv")
scores_m3 = need("salary_scores_v0.csv")
scores, SCORES_M4 = newest("salary_scores_v1.csv", "salary_scores_v0.csv")
report, _ = newest("salary_band_report_v1.csv", "salary_band_report_v0.csv")
clusters, CLUSTERS_M4 = newest("clusters_v1.csv", "clusters_v0.csv")
sweep, _ = newest("cluster_k_sweep_v1.csv", "cluster_k_sweep_v0.csv")
leak = read("salary_leakage_v1.csv")
drivers = read("salary_importance_v1.csv")
rules_eval = read("rules_eval_v1.csv")
support_sweep = read("rules_support_sweep_v1.csv")
cluster_eval = read("cluster_eval_v1.csv")

top_rule = rules.iloc[0]
best = scores.loc[scores["macro_f1"].idxmax()]
models_only = scores[scores["model"] != "Always guess one band"]
best_by_clues = models_only.groupby("features")["macro_f1"].max()
guess = scores[scores["model"] == "Always guess one band"]["macro_f1"].iloc[0]
families = clusters[clusters["kind"] == "Job family"].sort_values("postings", ascending=False)
n_groups = len(clusters)

# ---------------------------------------------------------------- header
st.title("AI Job-Market Skill Miner", icon=":material/analytics:")
st.caption("1,578 LinkedIn job ads for data and AI roles (2023–24): the skills they ask for, the job families, and what predicts pay.")

with st.container(horizontal=True):
    st.metric("Job ads analysed", "1,578", help="123,849 LinkedIn ads → 1,753 data/AI titles → 1,578 after removing repeats", border=True)
    st.metric("Most asked-for skill", name(skills.iloc[0]["skill"]), f"{skills.iloc[0]['share']:.0%} of ads", delta_arrow="off", border=True)
    st.metric("Strongest skill pair", f"{top_rule['lift']:.0f}× more than chance", f"{name(top_rule['if'])} + {name(top_rule['then'])}", delta_arrow="off", border=True)
    st.metric("Job families found", f"{len(families)}", f"of {n_groups} groups", delta_arrow="off", border=True)
    st.metric("Pay-band model score", f"{best['macro_f1']:.2f}", f"{best['macro_f1'] - best_by_clues['Job details only']:+.2f} with skills or job family", delta_arrow="off",
              help=f"Macro-F1 (0 to 1){', models tuned inside 5-fold cross-validation' if SCORES_M4 else ''}. Always guessing one band scores {guess:.2f}.", border=True)

tab_skills, tab_pay, tab_families, tab_eval = st.tabs([
    ":material/school: Skills",
    ":material/payments: Pay bands",
    ":material/work: Job families",
    ":material/fact_check: Evaluation",
])

# ---------------------------------------------------------------- skills
with tab_skills:
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.subheader("Skills employers ask for most", icon=":material/trending_up:")
            chart = skills.assign(Skill=skills["skill"].map(name), share=(skills["share"] * 100).round(1))
            st.bar_chart(chart, x="Skill", y="share", x_label="", y_label="Share of job ads (%)", horizontal=True, sort="-share", height=430,
                         alt="Share of ads per skill, teamwork and communication first, then Python and SQL")
            st.caption("Teamwork and communication may count a little high: general company text uses these words too.")
    with right:
        with st.container(border=True):
            st.subheader("Skills that go together", icon=":material/link:")
            all_skills = sorted(set(rules["if"]) | set(rules["then"]), key=name)
            pick = st.selectbox("Pick a skill you know", all_skills, index=all_skills.index("tensorflow") if "tensorflow" in all_skills else 0, format_func=name)
            found = []
            for _, r in rules.iterrows():
                if r["if"] == pick:
                    found.append((r["lift"], r["then"], f"{round(r['confidence'] * 10)} in 10 {name(pick)} ads also ask for {name(r['then'])}"))
                elif r["then"] == pick:
                    found.append((r["lift"], r["if"], f"{round(r['confidence'] * 10)} in 10 {name(r['if'])} ads also ask for {name(pick)}"))
            for lift, other, sentence in sorted(found, reverse=True):
                st.metric(name(other), f"{lift:.1f}× more than chance", sentence, delta_arrow="off", border=True)
            st.caption("Learn the pair, not just one skill.")
        with st.container(border=True):
            st.subheader("Most common skill trios", icon=":material/group_work:")
            trio = pd.DataFrame({"Skills together": groups["group"].map(lambda g: " · ".join(name(w) for w in g.split(" + "))),
                                 "Share of ads": (groups["support"] * 100).round(1)}).head(5)
            st.dataframe(trio, hide_index=True, column_config={
                "Skills together": st.column_config.TextColumn(width="medium"),
                "Share of ads": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=30, width="small"),
            }, alt="Most common groups of three skills, led by teamwork, communication and Python")

    with st.expander("Exact numbers (association rules)", icon=":material/table_chart:"):
        st.caption("Support: share of all ads with both skills. Confidence: of the ads with the first skill, the share that also have the second. "
                   "Lift: how many times more often the two appear together than by chance. FP-Growth, minimum support 5%, 58 skills searched, 56 kept, 862 rules.")
        st.dataframe(rules.rename(columns={"if": "If an ad asks for", "then": "it also asks for", "support": "Support", "confidence": "Confidence", "lift": "Lift"}),
                     hide_index=True, alt="Top 15 skill rules with support, confidence and lift")

# ---------------------------------------------------------------- pay bands
with tab_pay:
    with st.container(horizontal=True):
        for _, b in bands.iterrows():
            st.metric(f"{b['band']} pay band", f"${b['min_usd']:,.0f} – ${b['max_usd']:,.0f}", f"{b['postings']} ads", delta_arrow="off", border=True,
                      help="Yearly pay in USD. The 552 ads with pay were sorted and cut into 3 equal bands.")
    left, right = st.columns([3, 2])
    order = ["Job details only", "+ skills", "+ job family", "+ skills + job family"]
    with left:
        with st.container(border=True):
            st.subheader("Do skills tell us the pay?", icon=":material/model_training:")
            short = {"Job details only": "Job details only", "+ skills": "Job details + skills", "+ job family": "Job details + job family", "+ skills + job family": "Job details + skills + job family"}
            steps = pd.DataFrame({
                "Clues": ["Always guess one band"] + [short[o] for o in order],
                "Score": [guess] + [best_by_clues[o] for o in order],
                "Kind": ["No model"] + ["Best model"] * len(order),
            })
            st.markdown(
                f"**Job details alone (level, work type, remote) score {best_by_clues['Job details only']:.2f}. "
                f"Add the skills in the ad and the score rises to {best_by_clues['+ skills']:.2f}.** "
                f"Always guessing one band scores {guess:.2f}."
            )
            steps["Label"] = steps["Score"].map(lambda v: f"{v:.3f}")
            base_chart = alt.Chart(steps).encode(
                y=alt.Y("Clues:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
                x=alt.X("Score:Q", title="Score (macro-F1, 0 to 1)", scale=alt.Scale(domain=[0, 0.8])),
            )
            bars = base_chart.mark_bar(cornerRadiusEnd=3).encode(
                color=alt.Color("Kind:N", legend=None, sort=["Best model", "No model"]),
                tooltip=["Clues", "Score"],
            )
            labels = base_chart.mark_text(align="left", dx=6, fontSize=13, color="#e3e4e9").encode(text="Label:N")
            st.altair_chart((bars + labels).properties(height=240),
                            alt="Score with each set of clues: " + ", ".join(f"{c} {s:.2f}" for c, s in zip(steps["Clues"], steps["Score"])))
            st.caption("Score = macro-F1 over 5-fold cross-validation, best of 3 models per row."
                       + (" Each model was tuned inside the training folds only (nested cross-validation)." if SCORES_M4 else ""))
    with right:
        with st.container(border=True):
            st.subheader("How well each band is guessed", icon=":material/target:")
            rep = report.assign(band=pd.Categorical(report["band"], ["Low", "Mid", "High"], ordered=True)).sort_values("band")
            st.bar_chart(rep.rename(columns={"band": "Band"}), x="Band", y="f1", horizontal=True, sort=False, x_label="", y_label="F1 score", height=200,
                         alt="F1 per band: " + ", ".join(f"{b} {f:.2f}" for b, f in zip(rep["band"], rep["f1"])))
            hardest = rep.loc[rep["f1"].idxmin(), "band"]
            st.caption(f"{hardest} is the hardest band" + (": it gets mixed with both neighbours." if hardest == "Mid" else "."))
        with st.container(border=True):
            st.subheader("What the model leans on", icon=":material/insights:")
            if drivers is not None:
                top3 = [name(f) for f in drivers["feature"].head(3)]
                st.markdown("\n".join(f"{i}. **{t}**" for i, t in enumerate(top3, 1)))
                st.caption("Random forest with all clues: drop in score when the clue is shuffled on hidden folds (use, not cause).")
            else:
                st.markdown("1. Being in the **data / BI analyst** family\n2. Asking for **machine learning**\n3. Mentioning **leadership**")
                st.caption("Random forest feature importance (use, not cause).")

    with st.expander("Exact numbers (salary model)", icon=":material/table_chart:"):
        shuffle_row = check(leak, "Label shuffle (best model)") if leak is not None else None
        if SCORES_M4:
            note = "Job details = experience level, work type, remote. Every model was tuned inside each training fold (nested 5-fold cross-validation)."
            if shuffle_row is not None:
                note += f" Label-shuffle check: {float(shuffle_row['value']):.3f} (guessing is about 0.33), so nothing leaks the answer."
        else:
            note = ("Job details = experience level, work type, remote. Random forest: 300 trees. Train score far above test score means the forest memorises (to tune in M4). "
                    "Label-shuffle check: 0.332 ± 0.041, the same as random guessing, so nothing leaks the answer.")
        st.caption(note)
        comp = models_only.copy()
        comp["Clues"] = pd.Categorical(comp["features"].map({"Job details only": "Job details", "+ skills": "+ skills", "+ job family": "+ family", "+ skills + job family": "+ both"}),
                                       ["Job details", "+ skills", "+ family", "+ both"], ordered=True)
        comp = comp.rename(columns={"model": "Model"}).sort_values("Clues")
        st.bar_chart(comp, x="Clues", y="macro_f1", color="Model", stack=False, horizontal=True, sort=False, x_label="", y_label="Score (macro-F1)", height=360,
                     alt="Model scores by clue set")
        wide = scores.pivot(index="model", columns="features", values="macro_f1")[order]
        st.dataframe(wide, alt="Macro-F1 of every model and clue set")
        st.dataframe(report.rename(columns={"band": "Band", "precision": "Precision", "recall": "Recall", "f1": "F1", "postings": "Ads"}), hide_index=True,
                     alt="Precision, recall and F1 per pay band")

# ---------------------------------------------------------------- job families
with tab_families:
    left, right = st.columns([3, 2])
    k_rows = sweep[(sweep["k"] >= 3) & (sweep["k"] <= 8)]
    k_best = int(k_rows.loc[k_rows["silhouette"].idxmax(), "k"])
    with left:
        with st.container(border=True):
            st.subheader("Groups found in the ad text", icon=":material/hub:")
            size = pd.DataFrame({"Group": clusters["name"], "Kind": clusters["kind"],
                                 "Share of ads (%)": (clusters["postings"] / clusters["postings"].sum() * 100).round(1)})
            bars = alt.Chart(size).mark_bar(cornerRadiusEnd=3).encode(
                x=alt.X("Share of ads (%):Q", title="Share of ads (%)"),
                y=alt.Y("Group:N", sort="-x", title=None, axis=alt.Axis(labelLimit=260)),
                color=alt.Color("Kind:N", sort=["Job family", "Doubtful", "Not a job family"], legend=alt.Legend(title=None, orient="bottom")),
                tooltip=["Group", "Kind", "Share of ads (%)"],
            ).properties(height=300)
            st.altair_chart(bars, alt=f"{n_groups} groups by size; {len(families)} are real job families")
            st.caption(("Company names, numbers and legal, benefits and pay words were removed from the text first. " if CLUSTERS_M4 else "")
                       + f"k-means on the ad text (TF-IDF → 50 topics). {len(families)} of {n_groups} groups are real job families.")
    with right:
        with st.container(border=True):
            st.subheader(f"Why {n_groups} groups?", icon=":material/tune:")
            st.line_chart(sweep, x="k", y="silhouette", x_label="Number of groups (k)", y_label="Silhouette", height=220,
                          alt=f"Silhouette for k from 2 to 10; {k_best} is the best between 3 and 8")
            st.caption(f"k = {k_best} has the highest silhouette between 3 and 8 ({sweep['silhouette'].max():.2f} at most over all k). "
                       "Low silhouette means the groups overlap.")

    for start in range(0, len(families), 4):
        cards = st.columns(4)
        for col, (_, fam) in zip(cards, families.iloc[start:start + 4].iterrows()):
            with col:
                with st.container(border=True, height="stretch"):
                    st.markdown(f"**{fam['name']}**")
                    st.caption(f"{fam['postings']} ads · {fam['postings'] / clusters['postings'].sum():.0%}")
                    st.markdown(" ".join(f":violet-badge[{w.strip()}]" for w in str(fam["top_words"]).split(",")[:4]))
                    st.caption("Typical titles: " + str(fam["top_titles"]).replace("; ", ", "))
                    if "median_pay_usd" in fam and pd.notna(fam["median_pay_usd"]):
                        st.caption(f"Median pay: ${fam['median_pay_usd']:,.0f} ({fam['pay_postings']} ads with pay)")

    with st.expander("Exact numbers (clustering)", icon=":material/table_chart:"):
        if cluster_eval is not None:
            st.caption(" · ".join(f"{r['check']}: {num(r['value'])}" for _, r in cluster_eval.iterrows()))
        else:
            st.caption("TF-IDF 1,578 × 5,000, SVD to 50 components (23.1% of variance kept), k-means with seed 42. Stability over 5 seeds: mean ARI 0.714 (lowest 0.591). "
                       "k-means against hierarchical (ward): ARI 0.495.")
        st.dataframe(clusters.rename(columns={"cluster": "Cluster", "name": "Name", "kind": "Kind", "postings": "Ads", "top_words": "Top words", "top_titles": "Top titles",
                                              "median_pay_usd": "Median pay (USD)", "pay_postings": "Ads with pay"}),
                     hide_index=True, alt="All groups with sizes, top words and top titles")
        st.dataframe(sweep.rename(columns={"inertia": "Inertia", "silhouette": "Silhouette"}), hide_index=True, alt="Inertia and silhouette for k from 2 to 10")

# ---------------------------------------------------------------- evaluation
with tab_eval:
    st.caption("M4: each technique is checked against a simple baseline, with cross-validation or a data split, and with a leakage check.")

    with st.container(border=True):
        st.subheader("Pay-band model", icon=":material/payments:")
        if SCORES_M4 and leak is not None:
            rf4 = scores[(scores["model"] == "Random forest") & (scores["features"] == "+ skills + job family")].iloc[0]
            rf3 = scores_m3[(scores_m3["model"] == "Random forest") & (scores_m3["features"] == "+ skills + job family")].iloc[0]
            shuffle_row = check(leak, "Label shuffle (best model)")
            with st.container(horizontal=True):
                st.metric("Best model", f"{best['macro_f1']:.3f}", f"{best['model']}, {best['features']}", delta_arrow="off", border=True,
                          help="Macro-F1, nested 5-fold cross-validation: tuned on 4 parts, tested on the 5th.")
                st.metric("Always guess one band", f"{guess:.3f}", "the floor to beat", delta_arrow="off", border=True)
                if shuffle_row is not None:
                    st.metric("Label-shuffle check", f"{float(shuffle_row['value']):.3f}", "guessing is about 0.33", delta_arrow="off", border=True)
                st.metric("Random forest train−test gap", f"{rf4['train_f1'] - rf4['macro_f1']:.3f}", f"M3 not tuned: {rf3['train_f1'] - rf3['macro_f1']:.3f}",
                          delta_arrow="off", border=True, help="Train score minus test score. A smaller gap = less memorising.")
            st.dataframe(leak.assign(value=leak["value"].map(lambda v: "" if pd.isna(v) else num(v)))[["check", "value", "detail", "verdict"]]
                         .rename(columns={"check": "Leakage check", "value": "Value", "detail": "Detail", "verdict": "Verdict"}),
                         hide_index=True, alt="Leakage checks of the salary model")
            if drivers is not None:
                d = drivers.head(10).assign(Clue=drivers["feature"].head(10).map(name))
                st.altair_chart(alt.Chart(d).mark_bar(cornerRadiusEnd=3).encode(
                    x=alt.X("importance:Q", title="Drop in macro-F1 when the clue is shuffled"),
                    y=alt.Y("Clue:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
                    tooltip=["Clue", "importance", "std"]).properties(height=280),
                    alt="Top 10 clues the random forest needs, by permutation importance")
                st.caption("Random forest with all clues, permutation importance on hidden folds (use, not cause).")
            if "params" in scores.columns:
                with st.expander("Settings chosen by tuning", icon=":material/tune:"):
                    st.dataframe(scores.pivot(index="model", columns="features", values="params")[order], alt="Setting each model chose most often")
        else:
            st.info("Comes from ahtisham_m4_salary_eval.ipynb (M4): nested cross-validation, leakage checks and drivers.", icon=":material/hourglass_empty:")

    left, right = st.columns(2)
    with left:
        with st.container(border=True, height="stretch"):
            st.subheader("Skill rules", icon=":material/link:")
            if rules_eval is not None:
                real = check(rules_eval, "Rules found (real skills, min support 5%)")
                shuf = check(rules_eval, "Rules found (shuffled skills, mean of 5)")
                lift_r = check(rules_eval, "Highest lift of any skill pair (real)")
                lift_s = check(rules_eval, "Highest lift of any skill pair (shuffled, mean of 5)")
                stab = check(rules_eval, "Top-20 rules stable in both halves")
                with st.container(horizontal=True):
                    if real is not None and shuf is not None:
                        st.metric("Rules: real skills", num(real["value"]), f"shuffled baseline: {num(shuf['value'])}", delta_arrow="off", border=True)
                    if lift_r is not None and lift_s is not None:
                        st.metric("Highest lift", num(lift_r["value"]), f"shuffled: {num(lift_s['value'])}", delta_arrow="off", border=True)
                    if stab is not None:
                        st.metric("Stable in both halves", f"{num(stab['value'])} of 20", "top rules", delta_arrow="off", border=True)
                if support_sweep is not None:
                    sw = support_sweep.assign(**{"Minimum support": support_sweep["min_support"].map(lambda v: f"{v:.0%}")})
                    st.bar_chart(sw, x="Minimum support", y="rules", x_label="Minimum support", y_label="Rules found", sort=False, height=200,
                                 alt="Rules found at minimum support 3%, 5% and 10%")
                    st.caption("Lower minimum support finds many more, rarer rules; 5% keeps the common, solid ones.")
            else:
                st.info("Comes from quratulain_m4_v001_rules.ipynb (M4): shuffled baseline, minimum support and stability.", icon=":material/hourglass_empty:")
    with right:
        with st.container(border=True, height="stretch"):
            st.subheader("Job families", icon=":material/hub:")
            if cluster_eval is not None:
                sil = check(cluster_eval, "Silhouette")
                rnd = check(cluster_eval, "Silhouette of random groups")
                ari = check(cluster_eval, "Stability over 5 seeds (mean ARI)")
                ward = check(cluster_eval, "k-means vs hierarchical (ward), ARI")
                with st.container(horizontal=True):
                    if sil is not None and rnd is not None:
                        st.metric("Silhouette", num(sil["value"]), f"random groups: {num(rnd['value'])}", delta_arrow="off", border=True)
                    if ari is not None:
                        st.metric("Stability (ARI)", num(ari["value"]), str(ari["detail"]), delta_arrow="off", border=True)
                    if ward is not None:
                        st.metric("k-means vs hierarchical", num(ward["value"]), "ARI", delta_arrow="off", border=True)
                st.dataframe(cluster_eval.assign(value=cluster_eval["value"].map(num)).rename(columns={"check": "Check", "value": "Value", "detail": "Note"}),
                             hide_index=True, alt="Clustering checks")
            else:
                st.info("Comes from rija_m4_clusters_eval.ipynb (M4): random baseline, stability and hierarchical check.", icon=":material/hourglass_empty:")

st.caption("Data: Kaggle “LinkedIn Job Postings 2023–24” (version 13), mostly US ads. It shows what employers ask for, not a promise of a job. "
           "Team P08, NUST: Ahtisham (salary model, app), Rija (job families), Quratulain (skill rules).")
