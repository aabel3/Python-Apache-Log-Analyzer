# Verification

## Run the suite

```bash
python3 -m unittest discover -s tests -v
```

The 26 tests use [`examples/sample-access.log`](../examples/sample-access.log), which has 25 lines: 24 valid entries and 1 line that is not a log entry.

## Expected results for the sample log

| Question | Menu path | Expected |
|---|---|---|
| Total requests with code 200 | `1` → `1` | `Total successful requests (200): 14` |
| Requests from internal IPs | `1` → `2` | `Requests from internal IPs (142.204.*): 6` |
| Requests for the lab path | `1` → `3` | `Requests for /lab: 6` |
| Total 404 requests | `2` → `1` | `Total 'Not Found' requests (404): 7` |
| 404 requests with `hidebots` | `2` → `2` | `404 requests with 'hidebots': 3` |
| IPs that caused a 404 | `2` → `3` | `203.0.113.25`, `198.51.100.44`, `142.204.22.17`, `198.51.100.7`, `142.204.31.8` |

The counts can be cross-checked with standard tools:

```bash
grep -c '" 200 ' examples/sample-access.log        # 14
grep -c '^142\.204\.' examples/sample-access.log   # 6
grep -c '" 404 ' examples/sample-access.log        # 7
grep '" 404 ' examples/sample-access.log | grep -c hidebots   # 3
```

## Test cases

| Area | Case | Expected |
|---|---|---|
| Loading | one valid file | all 25 lines loaded, `Loading <file>` printed |
| Loading | two files | lines from both are combined (50) |
| Loading | missing file | `Error: File <name> not found.` |
| Loading | directory instead of a file | `Error: Could not read <name> (...)` |
| Loading | missing file plus a good one | the good file still loads |
| Counting | each of the six counts on the sample log | values in the table above |
| Counting | malformed line | ignored, counts `0` |
| Counting | `-` in the bytes field | line still parsed |
| Counting | empty data | counts `0` |
| Counting | changed `INTERNAL_PREFIX` | count follows the new prefix |
| Menus | `q` | leaves the menu |
| Menus | unknown option (main menu and submenu) | `Invalid option. Try again.` |
| Menus | `1`, `1` then `q`, `q` | shows the 200 count |
| Menus | `2`, `2` then `q`, `q` | shows the hidebots count |
| Menus | `" 1 "`, `Q`, `" Q "` | input is trimmed and case-insensitive |
| Command line | no arguments | error and usage text, exit `1` |
| Command line | `--default` with no files | error, exit `1` |
| Command line | `-d <file>` | prints only the 200 count, exit `0` |
| Command line | only a missing file | `No log lines were loaded`, exit `1` |
| Command line | menu session over standard input | prints the 404 IPs, exit `0` |

## Manual checklist

- [ ] `./scripts/apache_log_analyzer.py` with no arguments prints the error and usage
- [ ] `./scripts/apache_log_analyzer.py nofile.log` reports the missing file and exits
- [ ] Menu choices and `q` work in all three menus
- [ ] Results match the table above on the sample log
