from abc import ABC, abstractmethod


# Interface (Contract)
class ILogSource(ABC):
    
    @abstractmethod
    def get_logs(self) -> list[str]:
        """ดึงข้อมูล Logs กลับมาเป็น List ของ String"""
        pass