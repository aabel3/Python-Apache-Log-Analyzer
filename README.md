# Python Apache Log Analyzer

A menu-driven **Python 3** command-line tool that loads one or more **Apache access logs** and answers common questions about them: how many **successful (200)** requests there were, how many came from an **internal network**, how many were for a **chosen path**, how many **404 Not Found** errors occurred, how many of those were probes for `hidebots`, and **which IP addresses** caused them. It has no dependencies, handles bad files and bad input, and ships with a **unit test suite** and a **sample log**.

![Language](https://img.shields.io/badge/Language-Python%203-3776AB)
![Tests](https://img.shields.io/badge/Tests-26%20passing-2E7D32)
![Platform](https://img.shields.io/badge/Platform-Linux-FCC624)

**Last updated:** December 4, 2026

---

## 📚 Project Objectives

- Parse Apache access log lines with one reusable regular expression
- Load several log files into a single list and keep going when one is missing or unreadable
- Count requests by status code, source network and URL, and list unique offending IPs
- Provide an interactive menu with nested submenus and input checking, plus a one-shot `--default` mode
- Cover the parsing, menus and command-line behavior with automated tests

---

## 🗺️ Architecture

[![Log analyzer flow](docs/images/architecture.svg)](docs/images/architecture.svg)

---

## 📂 Repository Layout

```
Python-Apache-Log-Analyzer/
├── README.md
├── .gitignore
├── docs/
│   ├── images/architecture.svg
│   ├── architecture.md             # functions, data flow and design notes
│   ├── setup.md
│   ├── verification.md             # test cases and expected output
│   └── troubleshooting.md
├── examples/
│   └── sample-access.log           # synthetic log for trying the tool
├── scripts/
│   └── apache_log_analyzer.py
└── tests/
    └── test_apache_log_analyzer.py
```

---

## 🧰 Requirements

- Python 3.6 or newer
- Apache access logs in the common or combined format (or use the included sample)
- No third-party packages

---

## ⚙️ Setup

```bash
git clone https://github.com/aabel3/Python-Apache-Log-Analyzer.git
cd Python-Apache-Log-Analyzer
chmod +x scripts/apache_log_analyzer.py
```

More detail is in [docs/setup.md](docs/setup.md).

---

## 🖥️ Configuration

Two settings at the top of [`scripts/apache_log_analyzer.py`](scripts/apache_log_analyzer.py) control the "internal" and "lab" counts:

| Setting | Default | Meaning |
|---|---|---|
| `INTERNAL_PREFIX` | `"142.204"` | IPs starting with this text count as internal |
| `LAB_PATH` | `"/lab"` | requests whose URL contains this text count as lab requests |

Command-line options:

| Command | Behavior |
|---|---|
| `apache_log_analyzer.py LOG [LOG ...]` | load the logs and open the menu |
| `apache_log_analyzer.py --default LOG [LOG ...]` (or `-d`) | load the logs, print the 200 count and exit |

Exit codes: `0` success, `1` bad arguments or no log lines loaded.

---

## ✅ Usage & Verification

**One-shot mode:**

```bash
./scripts/apache_log_analyzer.py --default examples/sample-access.log
```

```
Loading examples/sample-access.log
Total successful requests (200): 14
```

**Interactive mode:**

```bash
./scripts/apache_log_analyzer.py examples/sample-access.log
```

```
Apache Log Analyser - Main Menu
===============================
1) Successful Requests
2) Failed Requests
q) Quit
What would you like to do? 2
```

Choosing `2`, then `3` in the Failed Requests menu prints the unique IPs behind the 404s:

```
IP addresses that caused 404:
203.0.113.25
198.51.100.44
142.204.22.17
198.51.100.7
142.204.31.8
```

**Run the tests:**

```bash
python3 -m unittest discover -s tests -v
```

```
Ran 26 tests in 0.114s

OK
```

The full list of test cases and expected results is in [docs/verification.md](docs/verification.md).

---

## 🔍 How It Works

1. The command line gives one or more log files. `--default` or `-d` selects the one-shot mode.
2. `load_logs()` opens each file and appends its lines to the global list `all_log_lines`. A missing or unreadable file prints an error and the others still load. If nothing loads, the tool exits with code `1`.
3. Every counting function loops over `all_log_lines` and matches each line with `LOG_PATTERN`. Lines that do not match (for example a corrupted line) are skipped.
4. Request counts use the status code and the request text. The 404 IP list uses a dictionary so each IP appears once, in the order first seen.
5. `main_menu()`, `successful_requests_menu()` and `failed_requests_menu()` loop until you enter `q`. Input is trimmed and case-insensitive, and anything else prints `Invalid option. Try again.`

---

## 🔐 Security Notes

- The tool only reads files and prints results. It never changes a log, runs a command or opens a network connection.
- Access logs hold IP addresses, which are personal data in many places. Keep real logs out of the repository; the included sample is synthetic.
- Files are opened with `errors='replace'`, so a log with stray binary bytes does not crash the tool.

---

## 📖 References

- [Apache log files](https://httpd.apache.org/docs/current/logs.html)
- [Python `re` module](https://docs.python.org/3/library/re.html)
- [Python `unittest` module](https://docs.python.org/3/library/unittest.html)
