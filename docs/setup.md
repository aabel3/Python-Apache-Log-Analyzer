# Setup

## 1. Check Python

```bash
python3 --version
```

Python 3.6 or newer is required.

## 2. Get the code

```bash
git clone https://github.com/aabel3/Python-Apache-Log-Analyzer.git
cd Python-Apache-Log-Analyzer
chmod +x scripts/apache_log_analyzer.py
```

## 3. Try it with the sample log

```bash
./scripts/apache_log_analyzer.py examples/sample-access.log
```

The sample is synthetic: documentation IP ranges (`203.0.113.0/24`, `198.51.100.0/24`, `192.0.2.0/24`) plus a few `142.204.*` addresses so the internal-network count has something to find. It also contains one line that is not a log entry, to show that bad lines are skipped.

## 4. Use your own logs

Apache usually writes its access log to `/var/log/apache2/access.log` on Debian and Ubuntu (`/var/log/httpd/access_log` on RHEL-based systems). Reading it normally needs `sudo` or membership in the `adm` group:

```bash
sudo ./scripts/apache_log_analyzer.py /var/log/apache2/access.log /var/log/apache2/access.log.1
```

Several files can be given at once. Compressed logs (`.gz`) are not read, so unpack them first with `gunzip -k`.

## 5. Adjust the settings

At the top of [`scripts/apache_log_analyzer.py`](../scripts/apache_log_analyzer.py):

```python
INTERNAL_PREFIX = "142.204"   # your internal network prefix
LAB_PATH = "/lab"             # the URL text you want to count
```

## 6. Run the tests

```bash
python3 -m unittest discover -s tests -v
```
