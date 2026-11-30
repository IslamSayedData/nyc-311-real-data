# NYC 311 service requests, March 2024 (real data)

Source: City of New York, 311 Service Requests from 2010 to Present, NYC Open Data, dataset erm2-nwe9.
https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9
NYC Open Data policy: datasets are available without licence requirement or usage restriction (https://cityofnewyork.github.io/opendatatsm/publicpolicies.html). The raw file is not included.

Re-pull the same data (all requests created in March 2024, 266,667 rows when I pulled it):
https://data.cityofnewyork.us/resource/erm2-nwe9.csv?$where=created_date between '2024-03-01T00:00:00' and '2024-03-31T23:59:59'&$limit=400000&$select=unique_key,created_date,closed_date,agency,complaint_type,descriptor,borough,incident_zip,status,open_data_channel_type,location_type
Save as nyc311.csv, create out/ and out/charts/, run `python p3.py` (needs pandas, matplotlib).

Files: q311.sql (nine queries, run in SQLite), p3.py (cleaning + loading + running the queries), p3_q*.csv (results), p3_cleaning_log.csv.
Requests with no closed date are excluded from response-time figures. 

---

Part of my data analytics portfolio: https://islam-abed.pages.dev
