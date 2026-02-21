from ui.main_windows import MainWindow
from services.csv_source import CsvLogSource
import sys
from PySide6.QtWidgets import QApplication

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # เปลี่ยนจาก FileLogSource หรือ MockLogSource มาเป็น CsvLogSource
    # โดยส่ง path ของไฟล์ csv เข้าไป
    data_source = CsvLogSource("logs.csv") 
    
    # ส่ง source เข้าไปใน MainWindow (Dependency Injection)
    window = MainWindow(data_source)
    window.show()
    
    sys.exit(app.exec())