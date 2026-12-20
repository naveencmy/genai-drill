# Database Schema and Benchmark Report



## 1. Overview



This document describes the PostgreSQL database schema, synthetic data seeding process, and query performance benchmarking for the Departmental Request & Circular Validator.



The database contains 10,001 records, including 10,000 synthetic records generated using the seed script.



## 2. Database Schema



The database uses a PostgreSQL table named `circular_records`.



### Table Structure



| Column | Data Type | Constraint |

|---|---|---|

| id | SERIAL | PRIMARY KEY |

| department | VARCHAR(20) | NOT NULL |

| title | VARCHAR(200) | NOT NULL |

| body | TEXT | NOT NULL |

| is_valid | BOOLEAN | NOT NULL |

| category | VARCHAR(50) | NOT NULL |

| summary | TEXT | NOT NULL |

| issues | JSONB | NOT NULL, default empty array |

| created_at | TIMESTAMP | NOT NULL, default CURRENT_TIMESTAMP |



### Constraints



The table contains three CHECK constraints:



– `chk_department_non_empty` – prevents empty department values.

– `chk_title_non_empty` – prevents empty titles.

– `chk_body_non_empty` – prevents empty body content.



### Indexes



– `circular_records_pkey` – primary key index on `id`.

– `idx_circular_created_at` – index on `created_at` for chronological queries.



## 3. Data Seeding



The project uses `scripts/seed_data.py` to generate synthetic circular records.



### Seeding Details



– Total records inserted: 10,000

– Batch size: 1,000

– Departments: CSE, ECE, MECH, CIVIL, ADMIN, EXAM

– Categories: Notice, Request, Event, Exam, Policy

– Invalid records: 20%



The script uses `psycopg2` and `execute_values()` to insert records in batches.



### Verification



SQL query:



```sql

SELECT COUNT(*) FROM circular_records;

```



Result: 10,001 records (1 existing record + 10,000 newly seeded records).



## 4. Query Performance Benchmarking



Query performance was tested using PostgreSQL `EXPLAIN ANALYZE`.



The same queries were executed with and without the `created_at` index to compare execution time and query plans.



### Benchmark 1: Records from the Last 30 Days



Query:



```sql

EXPLAIN ANALYZE

SELECT *

FROM circular_records

WHERE created_at > NOW() - INTERVAL '30 days';

```



Results:



| Metric | With Index | Without Index |

|---|---:|---:|

| Scan Method | Bitmap Index Scan + Bitmap Heap Scan | Sequential Scan |

| Rows Returned | 3,396 | 3,396 |

| Execution Time | 2.039 ms | 8.446 ms |



Observation:



With the index, PostgreSQL used a Bitmap Index Scan to locate matching records. Without the index, it performed a Sequential Scan across the table.



### Benchmark 2: Latest 20 CSE Circular Records



Query:



```sql

EXPLAIN ANALYZE

SELECT id, department, title, is_valid, created_at

FROM circular_records

WHERE department = 'CSE'

ORDER BY created_at DESC

LIMIT 20;

```



Results:



| Metric | With Index | Without Index |

|---|---:|---:|

| Scan Method | Index Scan Backward | Sequential Scan + Sort |

| Rows Returned | 20 | 20 |

| Execution Time | 0.421 ms | 3.749 ms |



Observation:



With the index, PostgreSQL scanned the date index backward to retrieve the latest records. Without the index, it scanned the table, filtered the CSE records, and sorted the results using top-N heapsort.



### Performance Summary



– Benchmark 1 was approximately 4.14 times faster with the index.

– Benchmark 2 was approximately 8.9 times faster with the index.



These timings represent individual benchmark runs and may vary depending on database cache, system load, and execution conditions.



## 5. Conclusion and Verification



The database schema was reviewed and verified successfully.



The following tasks were completed:



– Verified the `circular_records` table structure and constraints.

– Confirmed the primary key and `created_at` indexes.

– Inserted 10,000 synthetic records successfully.

– Verified a total of 10,001 records in the database.

– Used `EXPLAIN ANALYZE` to inspect query execution plans.

– Compared query performance with and without the `created_at` index.

– Restored and verified the index after benchmarking.



The benchmark results show that the `created_at` index improved the execution time of both tested queries in these runs.



This exercise provided practical experience with PostgreSQL schema design, data seeding, indexing, query execution plans, and performance benchmarking.





