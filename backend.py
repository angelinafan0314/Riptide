import ctypes as C
from pathlib import Path
import time

class Engine:
    def __init__(self, seed=None):
        root = Path(__file__).resolve().parent
        self.lib = C.CDLL(str(root / "riptide_engine.dll"))

        self.lib.rt_new.argtypes = [C.c_uint32]
        self.lib.rt_new.restype = C.c_void_p

        self.lib.rt_count.argtypes = [C.c_void_p, C.c_int]
        self.lib.rt_count.restype = C.c_int

        self.lib.IsGameOver.argtypes = [C.c_void_p]
        self.lib.IsGameOver.restype = C.c_int

        self.lib.get_stars.argtypes = [C.c_void_p]
        self.lib.get_stars.restype = C.c_int

        self.lib.get_current.argtypes = [C.c_void_p]
        self.lib.get_current.restype = C.c_int

        self.lib.get_crash_row.argtypes = [C.c_void_p]
        self.lib.get_crash_row.restype = C.c_int

        self.lib.get_crash_col.argtypes = [C.c_void_p]
        self.lib.get_crash_col.restype = C.c_int

        self.lib.rt_free.argtypes = [C.c_void_p]
        self.lib.rt_free.restype = None

        # Current Time for Seed
        if seed is None:
            seed = time.time_ns() & 0xFFFFFFFF

        self.lib.square_color.argtypes = [C.c_void_p, C.c_int, C.c_int]
        self.lib.square_color.restype = C.c_int

        self.lib.rescued_survivor_ID.argtypes = [C.c_void_p, C.c_int, C.c_int]
        self.lib.rescued_survivor_ID.restype = C.c_uint

        self.lib.get_lost_survivors.argtypes = [C.c_void_p, C.c_int, C.c_int]
        self.lib.get_lost_survivors.restype = C.c_int

        self.lib.get_lost_direction.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int]
        self.lib.get_lost_direction.restype = C.c_int

        self.lib.IsReadytoSearch.argtypes = [C.c_void_p, C.c_int, C.c_int]
        self.lib.IsReadytoSearch.restype = C.c_int

        self.lib.time_update.argtypes = [C.c_void_p, C.c_int]
        self.lib.time_update.restype = None

        # Call Function rt_new()
        self.handle = self.lib.rt_new(seed)

        # Stop if C if Function rt_new() Could Not Create the Game
        if not self.handle:
            raise MemoryError("Unable to create game")

    def count(self, state):
        # Call Function rt_count()
        # 0 Drifting; 1 Rescued; 2 Lost
        return self.lib.rt_count(self.handle, state)

    def IsGameOver(self):
        # Call function IsGameOver
        return bool(self.lib.IsGameOver(self.handle)) #True All Rescued or Lost

    def get_stars(self):
        # Call function get_stars
        return self.lib.get_stars(self.handle)

    def get_current(self):
        # Call function get_current
        # 0 up, 1 right, 2 down, 3 left.
        return self.lib.get_current(self.handle)

    def get_crash_row(self):
        # Call function get_crash_row
        return self.lib.get_crash_row(self.handle)

    def get_crash_col(self):
        # Call function get_crash_col
        return self.lib.get_crash_col(self.handle)

    def square_color(self, row, col):
        # Call function square_color
        # 0 ocean, 1 Searching; 2 Rescued; -1 Outside
        return self.lib.square_color(self.handle, row, col)

    def rescued_survivor_ids(self, row, col):
        # Call function rescued_survivor_ID
        rescued_ID = self.lib.rescued_survivor_ID(self.handle, row, col)

        # Collect IDs 
        survivor_ids = []
        for id in range(8):
            if rescued_ID & (1 << id):
                survivor_ids.append(id)

        return survivor_ids

    def get_lost_survivors(self, row, col):
        # Call function get_lost_survivors
        return self.lib.get_lost_survivors(self.handle, row, col)

    def get_lost_direction(self, row, col, direction):
        # Call function get_lost_direction
        return self.lib.get_lost_direction(self.handle, row, col, direction)

    def IsReadytoSearch(self, row, col):
        # Call function IsReadytoSearch
        return bool(self.lib.IsReadytoSearch(self.handle, row, col))
    
    def time_update(self, milliseconds):
        # Call function time_update
        self.lib.time_update(self.handle, milliseconds)

    def close(self):
        # Call Function rt_free()
        if self.handle:
            self.lib.rt_free(self.handle)

            self.handle = None