SELECT
    substr(datetime, 6, 2) AS month,
    MAX(aep_mw) AS peak_load
FROM "green_pulse_db"."green_pulse_raw_data_aashiq" 
WHERE substr(datetime, 1, 4) = '2017'
GROUP BY substr(datetime, 6, 2)
ORDER BY month;