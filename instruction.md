# Access Log Report

An Apache-style access log is available at `/app/access.log`. Write a deterministic JSON summary report to `/app/report.json`.

Success criteria:

1. Create `/app/report.json` as valid JSON.
2. The JSON object must contain exactly these top-level keys:
   - `total_requests`
   - `unique_ips`
   - `client_ips`
   - `method_counts`
   - `status_counts`
   - `path_counts`
   - `top_path`
3. Count every non-empty line in `/app/access.log` as one request.
4. `client_ips` must be the sorted list of distinct client IP addresses from the first field of each log line, and `unique_ips` must equal the number of entries in that list.
5. `method_counts` must map each HTTP method to its request count.
6. `status_counts` must map each HTTP status code, as a string, to its request count.
7. `path_counts` must map each requested path to its request count.
8. `top_path` must be the path with the highest request count. If there is a tie, choose the lexicographically smallest path.

For the supplied log, the expected summary is:

```json
{
  "total_requests": 6,
  "unique_ips": 3,
  "client_ips": ["10.0.0.5", "192.168.0.1", "192.168.0.2"],
  "method_counts": {"GET": 5, "POST": 1},
  "status_counts": {"200": 5, "401": 1},
  "path_counts": {"/about.html": 2, "/api/login": 1, "/index.html": 3},
  "top_path": "/index.html"
}
```
