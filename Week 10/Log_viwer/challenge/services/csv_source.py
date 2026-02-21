import csv
from interfaces.data_source import ILogSource

class CsvLogSource(ILogSource):
    def __init__(self, filepath):
        self.filepath = filepath

    def get_logs(self) -> list[str]:
        try:
            logs = []
            with open(self.filepath, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    # รวมข้อมูลใน row เป็น string เดียวกัน (เช่น column1, column2)
                    logs.append(", ".join(row))
            return logs
        except FileNotFoundError:
            return ["Error: CSV File not found"]