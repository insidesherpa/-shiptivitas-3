-- TYPE YOUR SQL QUERY BELOW

-- PART 1: Create a SQL query that maps out the daily average users before and after the feature change

-- Query A: Time series of Daily Active Users (used for mapping/graphing)
SELECT strftime('%Y-%m-%d', datetime(login_timestamp, 'unixepoch')) as login_date, 
       COUNT(DISTINCT user_id) as active_users
FROM login_history 
GROUP BY login_date;

-- Query B: The explicit average before and after the feature change (2018-06-02)
WITH daily_users AS (
    SELECT strftime('%Y-%m-%d', datetime(login_timestamp, 'unixepoch')) as login_date, 
           COUNT(DISTINCT user_id) as active_users 
    FROM login_history 
    GROUP BY login_date
)
SELECT 
    CASE WHEN login_date < '2018-06-02' THEN 'Before' ELSE 'After' END AS period,
    AVG(active_users) as avg_daily_users
FROM daily_users
GROUP BY period;

-- PART 2: Create a SQL query that indicates the number of status changes by card
SELECT cardID, COUNT(*) as status_changes 
FROM card_change_history 
WHERE oldStatus IS NOT NULL AND oldStatus != newStatus 
GROUP BY cardID;
