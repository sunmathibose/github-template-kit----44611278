# Test Log — AI-54 Online Course Recommender

| Test ID | Scenario | Input / Setup | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| T01 | Valid CSV upload | `data/course_catalogue.csv` (105 rows) | Preview & metrics shown | Pending run | TODO |
| T02 | Empty CSV file | 0-byte CSV | Clear error message | Pending run | TODO |
| T03 | Missing required column | CSV missing `prerequisite_id` | Clear missing-column error | Pending run | TODO |
| T04 | Level & skill filter | Level=`Beginner`, Skill=`SQL` | Filtered rows & pandas hours | Pending run | TODO |
| T05 | Profile JSON extraction | `"Beginner data analyst, 6 hrs/wk"` | JSON with goal, level, weekly_hours | Pending run | TODO |
| T06 | Prerequisite ordering | Course with `prerequisite_id` | Prereq appears before dependent | Pending run | TODO |
| T07 | Edge: Time exceeded | Tight weekly/total hours | Re-prompt or time warning | Pending run | TODO |
| T08 | Edge: Circular prereq | `A -> B -> A` cycle | Detected in Python without hang | Pending run | TODO |
| T09 | Weekly schedule split | 14h course at 6h/week | Split cleanly across weeks | Pending run | TODO |
| T10 | Missing API key | Unset `GROQ_API_KEY` | Clear configuration error | Pending run | TODO |

## Prompt Improvement & Re-Test
- **Single change made:** Added explicit prerequisite-before-dependent instruction and `max_total_hours` budget to system/user prompt.
- **Re-test outcome:** Record pass/fail comparison after running T06–T08.
