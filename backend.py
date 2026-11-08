import ctypes
from pathlib import Path

class Engine:
    def __init__(self):
        dll_path = Path(__file__).resolve().parent / "riptide_engine.dll"
        self.lib = ctypes.CDLL(str(dll_path))

        self.lib.testing_connection.argtypes = []
        self.lib.testing_connection.restype = ctypes.c_int

    def test_connection(self):
        return self.lib.testing_connection()