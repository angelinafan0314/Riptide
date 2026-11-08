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
    int lost[N][N]; //last in-bounds square
    int crash_r, crash_c, current; //row, column, direction
    int search_r, search_c, search_ms, drift_ms;
    uint32_t rng; //random generator
} Game;

// Direction Index:       0   1   2   3
// Direction:            up right down left
static const int dr[4] = {-1,0,1,0}, 
                 dc[4] = {0,1,0,-1}; 

static uint32_t random(Game *g) {
    uint32_t x = g->rng;

    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;

    g->rng = x;
    return x;
}

static int IsInside(int row, int col) {
    return row >= 0 && row < N &&
           col >= 0 && col < N;
}



API int rt_count(Game *g, int state) {
    int i, n = 0;

    for (i = 0; i < COUNT; i++) {
        n += g->people[i].state == state;
    }

    return n;
}

API Game *rt_new(uint32_t seed) {
    Game *g = calloc(1, sizeof(Game));

    if (g == NULL) {
        return NULL;
    }

    g->rng = seed ? seed : 1;

    //Randomly assign
    g->crash_r = random(g) % N; //Row
    g->crash_c = random(g) % N; //Column
    g->current = random(g) % 4; //Direction: 0 = up, 1 = right, 2 = down, 3 = left

    return g;
}

API void rt_free(Game *g) {
    free(g);
}

API int testing_connection(void) {
    return 8;
}  