# Troubleshooting

## `Error: No arguments provided.`

The tool needs at least one log file:

```bash
./scripts/apache_log_analyzer.py examples/sample-access.log
```

## `Error: File ... not found.`

Check the path. Paths are relative to the directory you run the command from.

## `Error: Could not read ... (Permission denied)`

Apache logs are usually readable only by root and the `adm` group. Run with `sudo`, or add yourself to the group and log in again:

```bash
sudo usermod -aG adm "$USER"
```

## `Error: No log lines were loaded.`

Every file given was missing, unreadable or empty. Fix the path and try again.

## All counts are 0

- The file may not be an Apache access log. A valid line starts with an IPv4 address and looks like the example in [architecture.md](architecture.md).
- Logs from a custom `LogFormat`, logs with IPv6 clients, or logs where the client is a hostname do not match `LOG_PATTERN`. Change the pattern at the top of the script.
- A `.gz` file is compressed. Unpack it first with `gunzip -k access.log.2.gz`.

## The internal or lab count is 0

Set `INTERNAL_PREFIX` and `LAB_PATH` at the top of the script to values that appear in your logs.

## `Invalid option. Try again.`

The menus accept only the listed numbers and `q`. Spaces and capital letters are ignored.

## `ModuleNotFoundError` when running the tests

Run the tests from the repository root:

```bash
cd Python-Apache-Log-Analyzer
python3 -m unittest discover -s tests -v
```
