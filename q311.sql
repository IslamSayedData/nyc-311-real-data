-- Q1: volume and share by agency
SELECT agency, COUNT(*) AS requests, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM req),1) AS pct FROM req GROUP BY agency ORDER BY requests DESC LIMIT 10;
-- Q2: top complaint types
SELECT complaint_type, COUNT(*) AS requests FROM req GROUP BY complaint_type ORDER BY requests DESC LIMIT 10;
-- Q3: median hours to close, by agency (agencies with 2,000+ closed requests). Median via window functions.
WITH c AS (SELECT agency, hours, ROW_NUMBER() OVER (PARTITION BY agency ORDER BY hours) rn, COUNT(*) OVER (PARTITION BY agency) n FROM req_closed)
SELECT agency, n AS closed_requests, ROUND(AVG(hours),1) AS median_hours FROM c WHERE n>=2000 AND rn IN ((n+1)/2,(n+2)/2) GROUP BY agency ORDER BY median_hours DESC;
-- Q4: share closed within 24h and after 7 days, by agency
SELECT agency, COUNT(*) AS closed_requests, ROUND(100.0*SUM(hours<=24)/COUNT(*),1) AS pct_within_24h, ROUND(100.0*SUM(hours>168)/COUNT(*),1) AS pct_over_7d FROM req_closed GROUP BY agency HAVING COUNT(*)>=2000 ORDER BY pct_over_7d DESC;
-- Q5: requests by hour of day
SELECT CAST(strftime('%H',created_date) AS INT) AS hour, COUNT(*) AS requests FROM req GROUP BY hour ORDER BY hour;
-- Q6: channel mix by agency (top 6 agencies)
SELECT agency, channel, COUNT(*) AS requests, ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (PARTITION BY agency),1) AS pct FROM req WHERE agency IN ('NYPD','HPD','DSNY','DOT','DEP','DOB') GROUP BY agency, channel ORDER BY agency, requests DESC;
-- Q7: noise complaints by borough and weekday type
SELECT borough, SUM(CASE WHEN strftime('%w',created_date) IN ('0','6') THEN 1 ELSE 0 END) AS weekend, SUM(CASE WHEN strftime('%w',created_date) NOT IN ('0','6') THEN 1 ELSE 0 END) AS weekday, COUNT(*) AS total FROM req WHERE complaint_type LIKE 'Noise%' AND borough<>'Unspecified' GROUP BY borough ORDER BY total DESC;
-- Q8: slowest complaint types (median hours, 1,000+ closed)
WITH c AS (SELECT complaint_type, hours, ROW_NUMBER() OVER (PARTITION BY complaint_type ORDER BY hours) rn, COUNT(*) OVER (PARTITION BY complaint_type) n FROM req_closed)
SELECT complaint_type, n AS closed_requests, ROUND(AVG(hours),1) AS median_hours FROM c WHERE n>=1000 AND rn IN ((n+1)/2,(n+2)/2) GROUP BY complaint_type ORDER BY median_hours DESC LIMIT 8;
-- Q9: daily volume (for the trend chart)
SELECT date(created_date) AS day, COUNT(*) AS requests FROM req GROUP BY day ORDER BY day;
