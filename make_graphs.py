"""Task 3: SQL queries, both graphs and three feature ideas.

Run from the repo folder (needs matplotlib): python make_graphs.py

# Shiptivity: ideas to increase daily active users

## What the data shows
- Average DAU went from 3.35 before the Kanban release (2018-06-02) to 11.79 after. DAU was already rising in May, so the release may not explain the whole increase.
- Monthly average DAU fell from 12.9 (July 2018) to 10.2 (January 2019).
- 58 cards are in progress, and have been for 54 days on average. 44 cards are in backlog, for 102 days on average.
- 21 of 100 users have not logged in since before 2019-01-02.

Targets below are assumptions to test with an A/B test, not forecasts.

## 1. Stale card reminders
- **Hypothesis:** Users come back more often if they are told which of their cards are stuck.
- **Expected impact:** Average DAU from about 10.2 (January) to 11.5, and fewer long-stuck cards.
- **Feature:** Cards get an owner. A card unchanged for 14 days is highlighted, and its owner gets a daily digest with a link to it.

```
+-- In progress ------------------+
| Kunde Group        ! 21 days    |
| Owner: Dawna       [Move] [Note]|
+---------------------------------+
```

## 2. Activity feed with @mentions
- **Hypothesis:** Users log in more when teammates' actions concern them directly.
- **Expected impact:** 10% higher DAU among users who receive at least one mention.
- **Feature:** Comments on cards, @mentions, and a feed of card moves since the last visit.

```
[Board]  [Activity (3)]
- Tama moved "Russel, Wilderman and Mante" to Complete
- Nadene mentioned you: "@Dawna please review"
```

## 3. Win-back email for inactive users
- **Hypothesis:** Some inactive users will return if they see what changed on the board.
- **Expected impact:** If 7 of the 21 inactive users return and are as active as the average user (about 12% of days), DAU rises by about 0.8.
- **Feature:** After 14 days without a login, send one email summarising board changes, with a link back.

```
14 days inactive -> email summary -> click -> board with changes highlighted
```

## Data needed next
`card_change_history` has no user ID, so card moves cannot be linked to logins. Recording who made each change would let us test ideas 1 and 2.
"""
import sqlite3
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# SQL queries (same as answer.sql)
SQL = r"""
-- TYPE YOUR SQL QUERY BELOW
-- SQLite. Kanban Board release date: 2018-06-02. Dates are UTC.

-- PART 1: Daily average users before and after the feature change

-- 1a. Daily active users (days with no login are counted as 0)
WITH RECURSIVE
range(first_day, last_day) AS (
  SELECT date(MIN(login_timestamp), 'unixepoch'), date(MAX(login_timestamp), 'unixepoch')
  FROM login_history
),
calendar(day) AS (
  SELECT first_day FROM range
  UNION ALL
  SELECT date(day, '+1 day') FROM calendar, range WHERE day < last_day
)
SELECT c.day,
       COUNT(DISTINCT l.user_id) AS daily_active_users,
       CASE WHEN c.day < '2018-06-02' THEN 'before' ELSE 'after' END AS period
FROM calendar c
LEFT JOIN login_history l ON date(l.login_timestamp, 'unixepoch') = c.day
GROUP BY c.day
ORDER BY c.day;

-- 1b. Average DAU before vs after
WITH RECURSIVE
range(first_day, last_day) AS (
  SELECT date(MIN(login_timestamp), 'unixepoch'), date(MAX(login_timestamp), 'unixepoch')
  FROM login_history
),
calendar(day) AS (
  SELECT first_day FROM range
  UNION ALL
  SELECT date(day, '+1 day') FROM calendar, range WHERE day < last_day
),
dau AS (
  SELECT c.day, COUNT(DISTINCT l.user_id) AS users
  FROM calendar c
  LEFT JOIN login_history l ON date(l.login_timestamp, 'unixepoch') = c.day
  GROUP BY c.day
)
SELECT CASE WHEN day < '2018-06-02' THEN 'before' ELSE 'after' END AS period,
       COUNT(*) AS days,
       ROUND(AVG(users), 2) AS avg_daily_active_users
FROM dau
GROUP BY period
ORDER BY period DESC;

-- PART 2: Number of status changes by card
-- Card creation rows (oldStatus IS NULL) are not counted as changes.

-- 2a. Total status changes per card (cards with no change show 0)
SELECT c.id AS card_id,
       c.name AS card_name,
       COUNT(h.id) AS status_changes
FROM card c
LEFT JOIN card_change_history h
       ON h.cardID = c.id
      AND h.oldStatus IS NOT NULL
      AND h.oldStatus <> h.newStatus
GROUP BY c.id, c.name
ORDER BY status_changes DESC, c.id;

-- 2b. Status changes by card, per day
SELECT date(h.timestamp, 'unixepoch') AS day,
       h.cardID AS card_id,
       c.name AS card_name,
       COUNT(*) AS status_changes
FROM card_change_history h
JOIN card c ON c.id = h.cardID
WHERE h.oldStatus IS NOT NULL
  AND h.oldStatus <> h.newStatus
GROUP BY day, h.cardID, c.name
ORDER BY day, h.cardID;
"""

queries, buffer = [], ""
for line in SQL.splitlines(keepends=True):
    buffer += line
    if sqlite3.complete_statement(buffer):
        queries.append(buffer)
        buffer = ""

db = sqlite3.connect("shiptivity.db")
daily, averages, per_card, per_card_day = [db.execute(q).fetchall() for q in queries]
db.close()

# Graph 1: daily active users before and after the release
release = date(2018, 6, 2)
days = [date.fromisoformat(r[0]) for r in daily]
users = [r[1] for r in daily]
avg = {period: value for period, _, value in averages}
rolling = [sum(users[max(0, i - 6):i + 1]) / len(users[max(0, i - 6):i + 1]) for i in range(len(users))]

plt.figure(figsize=(12, 5))
plt.plot(days, users, color="#b0c4de", linewidth=1, label="Daily active users")
plt.plot(days, rolling, color="#1f4e99", linewidth=2, label="7-day average")
plt.hlines(avg["before"], days[0], release, color="#d9534f", linestyle="--", label=f"Average before: {avg['before']}")
plt.hlines(avg["after"], release, days[-1], color="#2e8b57", linestyle="--", label=f"Average after: {avg['after']}")
plt.axvline(release, color="black", linewidth=1, label="Kanban release (2018-06-02)")
plt.title("Daily active users before and after the Kanban Board release")
plt.ylabel("Users")
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig("daily_active_users.png", dpi=150)
plt.close()

# Graph 2: status changes by card
fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8))
by_id = sorted(per_card)
top.bar([r[0] for r in by_id], [r[2] for r in by_id], color="#1f4e99")
top.set_title("Number of status changes by card")
top.set_xlabel("Card ID")
top.set_ylabel("Status changes")

totals = {}
for day, _, _, count in per_card_day:
    totals[date.fromisoformat(day)] = totals.get(date.fromisoformat(day), 0) + count
bottom.bar(list(totals), list(totals.values()), color="#2e8b57", width=1)
bottom.set_title("Status changes per day (all cards)")
bottom.set_ylabel("Status changes")
plt.tight_layout()
plt.savefig("card_status_changes.png", dpi=150)
plt.close()

print("Average DAU:", avg)
print("Total status changes:", sum(r[2] for r in per_card))
