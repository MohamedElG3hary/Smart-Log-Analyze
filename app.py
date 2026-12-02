import functools
import time


# 1. Generator Function: Reads the file lazily line-by-line (O(1) memory)
def read_logs(file_path):
    with open(file_path, "r") as f:
        for line in f:
            clean_line = line.strip()
            if clean_line:
                yield clean_line


# 2. Custom Decorator: Measures execution time in milliseconds
def measure_time(func):
    @functools.wraps(func)
    def inner(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000
        print(f"\n[Metrics] '{func.__name__}' executed in {elapsed_ms:.3f} ms")
        return result
    return inner


# 3. Data Model Class
class LogEntry:
    def __init__(self, timestamp, level, service, message):
        self.timestamp = timestamp
        self.level = level
        self.service = service
        self.message = message

    def __repr__(self):
        return f"LogEntry({self.timestamp} | {self.level} | {self.service}: {self.message})"


# 4. Core Engine & Custom Iterable
class LogAnalyzer:
    def __init__(self, file_path):
        self.file_path = file_path
        self.corrupted_count = 0

    def __iter__(self):
        # Reset corrupted counter on every fresh iteration
        self.corrupted_count = 0
        for line in read_logs(self.file_path):
            parts = line.split(" | ")
            if len(parts) == 4:
                yield LogEntry(parts[0], parts[1], parts[2], parts[3])
            else:
                self.corrupted_count += 1

    def filter_by_level(self, level):
        # Uses 'self' directly because LogAnalyzer is now an Iterable
        return [entry for entry in self if entry.level == level]

    def get_service_comparison(self):
        all_services = set()
        error_services = set()

        for entry in self:
            all_services.add(entry.service)
            if entry.level == "ERROR":
                error_services.add(entry.service)

        healthy_services = all_services ^ error_services
        return error_services, healthy_services

    @measure_time
    def generate_report(self):
        total_valid = 0
        level_counts = {}

        for entry in self:
            total_valid += 1
            level_counts[entry.level] = level_counts.get(entry.level, 0) + 1

        error_services, healthy_services = self.get_service_comparison()

        print("=== Smart Log Analysis Report ===")
        print(f"Total Valid Logs  : {total_valid}")
        print(f"Corrupted Skipped : {self.corrupted_count}")
        print(f"Counts by Level   : {level_counts}")
        print(f"Services w/ ERROR : {error_services}")
        print(f"Healthy Services  : {healthy_services}")


if __name__ == "__main__":
    analyzer = LogAnalyzer("server.log")
    analyzer.generate_report()

    print("\n--- Filtered ERROR Entries ---")
    for err in analyzer.filter_by_level("ERROR"):
        print(err)