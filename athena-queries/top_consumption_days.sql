SELECT
    substr(datetime, 1, 10) AS date,
    SUM(aep_mw) AS total_daily_consumption
FROM "green_pulse_db"."green_pulse_raw_data_aashiq"
GROUP BY substr(datetime, 1, 10)
ORDER BY total_daily_consumption DESC
LIMIT 5;