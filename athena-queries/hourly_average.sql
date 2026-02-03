SELECT
    substr(datetime, 12, 2) AS hour_of_day,
    AVG(aep_mw) AS average_load
FROM "green_pulse_db"."green_pulse_raw_data_aashiq"
GROUP BY substr(datetime, 12, 2)
ORDER BY hour_of_day;