#!/usr/bin/env python3
# apache_log_analyzer.py
# Menu-driven analyser for Apache access logs: counts successful (200) and
# failed (404) requests from one or more log files.
#
# Usage: ./apache_log_analyzer.py logfile [logfile ...]
#        ./apache_log_analyzer.py --default logfile [logfile ...]
#
# Written by: Avraham Abel

import sys
import re

# Settings: change these to match your own logs
INTERNAL_PREFIX = "142.204"   # IPs starting with this are counted as "internal"
LAB_PATH = "/lab"             # requests containing this text are counted as "lab" requests

# One access log line: IP, time, request, status code, bytes
LOG_PATTERN = re.compile(r'([\d\.]+) - - \[(.*?)\] "(.*?)" (\d+) ((\d+)|-).*')

# Global list to store all log lines
all_log_lines = []


def load_logs(file_list):
    """Loads all lines from the given log files into the global list all_log_lines."""
    for filename in file_list:
        print(f"Loading {filename}")
        try:
            with open(filename, 'r', errors='replace') as f:
                all_log_lines.extend(f.readlines())
        except FileNotFoundError:
            print(f"Error: File {filename} not found.")
        except OSError as err:
            print(f"Error: Could not read {filename} ({err.strerror}).")


def display_title(title):
    """Displays a formatted title with matching equal signs."""
    print(title)
    print("=" * len(title))


def main_menu():
    """Displays the main menu and handles navigation."""
    while True:
        display_title("Apache Log Analyser - Main Menu")
        print("1) Successful Requests")
        print("2) Failed Requests")
        print("q) Quit")
        choice = input("What would you like to do? ").strip().lower()
        if choice == '1':
            successful_requests_menu()
        elif choice == '2':
            failed_requests_menu()
        elif choice == 'q':
            break
        else:
            print("Invalid option. Try again.")


def successful_requests_menu():
    """Displays submenu for successful request analysis."""
    while True:
        display_title("Apache Log Analyser - Successful Requests Menu")
        print("1) How many total requests (Code 200)")
        print(f"2) How many requests from the internal network (IPs starting with {INTERNAL_PREFIX})")
        print(f"3) How many requests for {LAB_PATH}")
        print("q) Return to Main Menu")
        choice = input("What would you like to do? ").strip().lower()
        if choice == '1':
            total_requests_200()
        elif choice == '2':
            requests_from_internal()
        elif choice == '3':
            requests_for_lab()
        elif choice == 'q':
            break
        else:
            print("Invalid option. Try again.")


def failed_requests_menu():
    """Displays submenu for failed request analysis."""
    while True:
        display_title("Apache Log Analyser - Failed Requests Menu")
        print("1) How many total \"Not Found\" requests (Code 404)")
        print("2) How many 404 requests contained \"hidebots\" in the URL")
        print("3) Print all IP addresses that caused a 404 response")
        print("q) Return to Main Menu")
        choice = input("What would you like to do? ").strip().lower()
        if choice == '1':
            total_requests_404()
        elif choice == '2':
            requests_with_hidebots()
        elif choice == '3':
            ip_addresses_404()
        elif choice == 'q':
            break
        else:
            print("Invalid option. Try again.")


def total_requests_200():
    """Counts and prints total requests with HTTP status code 200."""
    count = 0
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and match.group(4) == '200':
            count += 1
    print(f"Total successful requests (200): {count}")


def requests_from_internal():
    """Counts and prints requests from IPs starting with INTERNAL_PREFIX."""
    count = 0
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and match.group(1).startswith(INTERNAL_PREFIX):
            count += 1
    print(f"Requests from internal IPs ({INTERNAL_PREFIX}.*): {count}")


def requests_for_lab():
    """Counts and prints requests containing LAB_PATH in the URL."""
    count = 0
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and LAB_PATH in match.group(3):
            count += 1
    print(f"Requests for {LAB_PATH}: {count}")


def total_requests_404():
    """Counts and prints total requests with HTTP status code 404."""
    count = 0
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and match.group(4) == '404':
            count += 1
    print(f"Total 'Not Found' requests (404): {count}")


def requests_with_hidebots():
    """Counts and prints 404 requests that contain 'hidebots' in the URL."""
    count = 0
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and match.group(4) == '404' and "hidebots" in match.group(3):
            count += 1
    print(f"404 requests with 'hidebots': {count}")


def ip_addresses_404():
    """Prints all unique IP addresses that caused a 404 response."""
    ip_dict = {}
    for line in all_log_lines:
        match = LOG_PATTERN.match(line)
        if match and match.group(4) == '404':
            ip_dict[match.group(1)] = True
    print("IP addresses that caused 404:")
    for ip in ip_dict.keys():
        print(ip)


# Main Script
if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("Error: No arguments provided.")
        print("Usage: apache_log_analyzer.py [--default | -d] logfile [logfile ...]")
        sys.exit(1)

    default_mode = args[0] in ['--default', '-d']
    files = args[1:] if default_mode else args
    if default_mode and not files:
        print("Error: No filenames provided with --default.")
        sys.exit(1)

    load_logs(files)
    if not all_log_lines:
        print("Error: No log lines were loaded.")
        sys.exit(1)

    if default_mode:
        total_requests_200()
    else:
        main_menu()
