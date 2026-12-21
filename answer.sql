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
