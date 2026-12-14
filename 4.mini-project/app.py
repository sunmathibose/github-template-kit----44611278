import json
import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(page_title="AI-54 Online Course Recommender", layout="wide")
st.title("AI-54: Online Course Recommender")
st.caption("Disclaimer: Recommended learning paths are suggestions only and do not guarantee employment or certificates.")

REQUIRED_COLUMNS = [
    "course_id",
    "title",
    "provider",
    "level",
    "hours",
    "skills_taught",
    "prerequisite_id",
]


def get_api_key() -> str:
    if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
        return str(st.secrets["GROQ_API_KEY"]).strip()
    return os.getenv("GROQ_API_KEY", "").strip()


def validate_catalogue(df: pd.DataFrame) -> tuple[pd.DataFrame | None, str | None]:
    if df is None or df.empty:
        return None, "The uploaded CSV file is empty."

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, f"Missing required columns: {', '.join(missing)}"

    cleaned = df.copy()
    cleaned["hours"] = pd.to_numeric(cleaned["hours"], errors="coerce")
    if cleaned["hours"].isna().any() or (cleaned["hours"] <= 0).any():
        return None, "Column `hours` must contain positive numbers."

    cleaned["course_id"] = cleaned["course_id"].astype(str).str.strip()
    cleaned["title"] = cleaned["title"].astype(str).str.strip()
    cleaned["provider"] = cleaned["provider"].astype(str).str.strip()
    cleaned["level"] = cleaned["level"].astype(str).str.strip()
    cleaned["skills_taught"] = cleaned["skills_taught"].fillna("").astype(str).str.strip()
    cleaned["prerequisite_id"] = cleaned["prerequisite_id"].fillna("").astype(str).str.strip()

    if cleaned["course_id"].duplicated().any():
        return None, "Duplicate `course_id` entries found in dataset."

    return cleaned, None


def extract_profile(client: Groq, goal_text: str, model: str) -> dict:
    resp = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract learner details into strict JSON with keys: "
                    '"goal" (string), "current_level" (string), and "weekly_hours" (number).'
                ),
            },
            {"role": "user", "content": goal_text},
        ],
    )
    return json.loads(resp.choices[0].message.content)


def request_ordered_path(
    client: Groq,
    profile: dict,
    candidate_df: pd.DataFrame,
    max_hours: float,
    model: str,
    feedback: str = "",
) -> list[dict]:
    # Send only needed columns to minimize token usage
    slim_rows = candidate_df[
        ["course_id", "title", "level", "hours", "skills_taught", "prerequisite_id"]
    ].head(40).to_dict(orient="records")

    system_prompt = (
        "You are an online course path planner. Select courses from the provided list "
        "and return an ORDERED list respecting `prerequisite_id` (any prerequisite must "
        "appear earlier in the list). Keep total hours <= max_hours when possible. "
        'Return strict JSON: {"path": [{"course_id": "...", "reason": "..."}]}'
    )
    user_payload = {
        "profile": profile,
        "max_total_hours": max_hours,
        "courses": slim_rows,
    }
    if feedback:
        user_payload["validation_feedback"] = feedback

    resp = client.chat.completions.create(
        model=model,
        temperature=0.1,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_payload)},
        ],
    )
    data = json.loads(resp.choices[0].message.content)
    path_items = data.get("path", [])
    if not isinstance(path_items, list):
        raise ValueError("Invalid `path` format in LLM response.")
    return path_items


def validate_path_in_python(
    path_items: list[dict],
    catalog_lookup: dict[str, dict],
    max_hours: float,
) -> tuple[bool, str, pd.DataFrame]:
    seen_ids: list[str] = []
    seen_set: set[str] = set()
    records: list[dict] = []

    for item in path_items:
        cid = str(item.get("course_id", "")).strip()
        reason = str(item.get("reason", "")).strip()
        if not cid or cid not in catalog_lookup:
            return False, f"Unknown or invalid course_id `{cid}` returned by model.", pd.DataFrame()
        if cid in seen_set:
            return False, f"Duplicate or circular course_id `{cid}` in path.", pd.DataFrame()

        course_row = catalog_lookup[cid]
        prereq = str(course_row.get("prerequisite_id", "")).strip()
        if prereq and prereq not in seen_set:
            return (
                False,
                f"Course `{cid}` requires prerequisite `{prereq}` to appear before it.",
                pd.DataFrame(),
            )

        seen_ids.append(cid)
        seen_set.add(cid)
        rec = dict(course_row)
        rec["course_id"] = cid
        rec["reason"] = reason or "Aligned with learner goal."
        records.append(rec)

    if not records:
        return False, "No courses were selected for the path.", pd.DataFrame()

    out_df = pd.DataFrame(records)
    total_hrs = float(out_df["hours"].sum())
    if total_hrs > max_hours + 1e-6:
        return (
            False,
            f"Total path hours ({total_hrs:.1f}h) exceed available time ({max_hours:.1f}h).",
            out_df,
        )

    return True, "Valid prerequisite order and time budget.", out_df


def build_weekly_schedule(path_df: pd.DataFrame, weekly_hours: float) -> pd.DataFrame:
    if path_df.empty or weekly_hours <= 0:
        return pd.DataFrame()
    schedule = []
    week_num = 1
    used_in_week = 0.0
    for _, row in path_df.iterrows():
        rem = float(row["hours"])
        while rem > 1e-9:
            avail = weekly_hours - used_in_week
            if avail <= 1e-9:
                week_num += 1
                used_in_week = 0.0
                avail = weekly_hours
            take = min(rem, avail)
            schedule.append({
                "Week": f"Week {week_num}",
                "course_id": row["course_id"],
                "title": row["title"],
                "hours_this_week": round(take, 2),
                "reason": row["reason"],
            })
            rem -= take
            used_in_week += take
    return pd.DataFrame(schedule)


# --- Sidebar ---
st.sidebar.header("Configuration")
model_name = st.sidebar.text_input("Groq Model", value=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))
available_weeks = st.sidebar.number_input("Available Weeks", min_value=1.0, max_value=52.0, value=6.0, step=1.0)

# --- Step 1: CSV Upload & Pandas Filtering ---
st.header("1. Course Catalogue Upload & Filtering")
uploaded_file = st.file_uploader("Upload course_catalogue.csv", type=["csv"])

if uploaded_file is None:
    st.info("Upload a CSV file (or use `data/course_catalogue.csv`) to get started.")
    st.stop()

try:
    raw_df = pd.read_csv(uploaded_file)
except Exception as exc:
    st.error(f"Failed to parse CSV file: {exc}")
    st.stop()

df, err_msg = validate_catalogue(raw_df)
if err_msg:
    st.error(err_msg)
    st.stop()

st.subheader("Catalogue Preview")
st.dataframe(df, use_container_width=True)

c1, c2 = st.columns(2)
level_options = sorted(df["level"].unique().tolist())
selected_levels = c1.multiselect("Filter by Level", options=level_options, default=level_options)

skill_options = sorted({
    s.strip()
    for cell in df["skills_taught"]
    for s in str(cell).split(";")
    if s.strip()
})
selected_skills = c2.multiselect("Filter by Skills Taught", options=skill_options, default=[])

filtered_df = df[df["level"].isin(selected_levels)]
if selected_skills:
    filtered_df = filtered_df[
        filtered_df["skills_taught"].apply(
            lambda cell: any(sk in [x.strip() for x in str(cell).split(";")] for sk in selected_skills)
        )
    ]

st.metric("Filtered Courses Count (pandas)", int(len(filtered_df)))
st.metric("Filtered Total Hours (pandas)", f"{float(filtered_df['hours'].sum()) if not filtered_df.empty else 0.0:.1f} hrs")

# --- Step 2: AI Path Generation & Python Validation Loop ---
st.header("2. Goal Input & Recommended Learning Path")
goal_input = st.text_area(
    "Describe your learning goal, current level, and weekly hours",
    placeholder="Example: I am a beginner wanting to become a data analyst in 3 months studying 6 hours per week.",
)

if st.button("Generate Learning Path"):
    api_key = get_api_key()
    if not api_key:
        st.error("GROQ_API_KEY is missing. Add it to `.env` or Streamlit `st.secrets`.")
        st.stop()
    if not goal_input.strip():
        st.error("Please enter a learning goal first.")
        st.stop()
    if filtered_df.empty:
        st.warning("No courses match your selected filters.")
        st.stop()

    client = Groq(api_key=api_key)
    try:
        profile = extract_profile(client, goal_input, model_name)
    except Exception as exc:
        st.error(f"Error extracting profile via Groq API: {exc}")
        st.stop()

    st.subheader("Extracted Learner Profile (JSON)")
    st.json(profile)

    weekly_hrs = float(profile.get("weekly_hours") or 5.0)
    if weekly_hrs <= 0:
        weekly_hrs = 5.0
    max_total_hours = float(available_weeks) * weekly_hrs

    catalog_lookup = filtered_df.set_index("course_id").to_dict(orient="index")
    feedback = ""
    valid = False
    path_df = pd.DataFrame()

    with st.spinner("Generating and validating course path..."):
        for attempt in range(2):
            try:
                raw_path = request_ordered_path(
                    client=client,
                    profile=profile,
                    candidate_df=filtered_df,
                    max_hours=max_total_hours,
                    model=model_name,
                    feedback=feedback,
                )
            except Exception as exc:
                st.error(f"Groq API / JSON parsing error: {exc}")
                st.stop()

            valid, validation_msg, path_df = validate_path_in_python(
                raw_path, catalog_lookup, max_total_hours
            )
            if valid:
                break
            feedback = validation_msg

    if not valid or path_df.empty:
        st.warning(f"Could not build a fully valid path within limits after re-prompt: {feedback}")
        if not path_df.empty:
            st.dataframe(path_df, use_container_width=True)
        st.stop()

    total_path_hours = float(path_df["hours"].sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Recommended Path Hours", f"{total_path_hours:.1f} hrs")
    m2.metric("Available Time Budget", f"{max_total_hours:.1f} hrs")
    m3.metric("Remaining Hours Buffer", f"{max_total_hours - total_path_hours:.1f} hrs")

    st.success(validation_msg)
    st.subheader("Ordered Course Path")
    st.dataframe(
        path_df[["course_id", "title", "provider", "level", "hours", "skills_taught", "prerequisite_id", "reason"]],
        use_container_width=True,
    )

    st.subheader("Weekly Schedule Timeline")
    sched_df = build_weekly_schedule(path_df, weekly_hrs)
    st.dataframe(sched_df, use_container_width=True)
