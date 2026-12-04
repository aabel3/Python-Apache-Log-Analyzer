# Architecture

![Log analyzer flow](images/architecture.svg)

## Data flow

1. **Input**: log file paths from the command line.
2. **Load**: `load_logs()` reads every line into the global list `all_log_lines`.
3. **Menu or one-shot**: the menus pick a counting function, or `--default` calls `total_requests_200()` directly.
4. **Count**: each counting function matches every line with `LOG_PATTERN` and counts or collects results.
5. **Output**: the result is printed to the terminal.

## Log line format

```
203.0.113.10 - - [04/Dec/2026:10:15:13 -0500] "GET /index.html HTTP/1.1" 200 8231 "-" "Mozilla/5.0"
```

`LOG_PATTERN` captures these groups:

| Group | Content | Example |
|---|---|---|
| 1 | client IP | `203.0.113.10` |
| 2 | timestamp | `04/Dec/2026:10:15:13 -0500` |
| 3 | request line | `GET /index.html HTTP/1.1` |
| 4 | status code | `200` |
| 5 | bytes sent, or `-` | `8231` |

## Functions

| Function | Purpose |
|---|---|
| `load_logs(file_list)` | read the files into `all_log_lines`, reporting files that cannot be read |
| `display_title(title)` | print a title underlined with `=` |
| `main_menu()` | top-level menu loop |
| `successful_requests_menu()` | submenu for 200 requests |
| `failed_requests_menu()` | submenu for 404 requests |
| `total_requests_200()` | count status `200` |
| `requests_from_internal()` | count IPs starting with `INTERNAL_PREFIX` |
| `requests_for_lab()` | count URLs containing `LAB_PATH` |
| `total_requests_404()` | count status `404` |
| `requests_with_hidebots()` | count `404` requests whose URL contains `hidebots` |
| `ip_addresses_404()` | print each IP that caused a `404`, once, in first-seen order |

## Design notes

- **Compiled pattern.** `LOG_PATTERN` is defined once at the top and reused, so the format is changed in one place.
- **Skipped lines.** A line that does not match the pattern is ignored and never stops a count.
- **Settings as constants.** `INTERNAL_PREFIX` and `LAB_PATH` are plain constants so the tool can be pointed at other logs without touching the functions.
- **Simple state.** The log lines live in one module-level list, which keeps the menu functions argument-free and the tests short (they just fill the list).
- **Error handling.** A missing file and an unreadable file (for example a directory or no permission) each get their own message, and the remaining files still load.

## Limits

- Only the common and combined log formats with an IPv4 client address are matched. IPv6 clients and custom `LogFormat` layouts are skipped.
- The status filters are exact: `200` and `404` only. Other codes (`301`, `304`, `500`) are not counted.
- Everything is held in memory, so very large logs use a lot of RAM.
- `.gz` rotated logs must be decompressed first.
