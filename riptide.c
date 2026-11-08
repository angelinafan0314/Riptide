#include <stdint.h>
#include <stdlib.h>

#define API __declspec(dllexport)

#define N 12
#define COUNT 8

typedef struct { 
    int row;
    int col;
    int state; //0 drifting, 1 rescued, 2 lost
} Survivor; 

typedef struct {
    Survivor people[COUNT];
    int rescued[N][N];
    int lost[N][N] //last in-bounds square
    int crash_r, crash_c, current; //row, column, direction
    int search_r, search_c, search_ms, drift_ms;
    uint32_t rng; //random generator
} Game;