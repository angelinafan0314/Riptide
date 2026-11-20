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
    int lost[N][N]; //last in-bounds 
    int lost_direction_count[N][N][4];
    int crash_r, crash_c, current; //row, column, direction
    int search_r, search_c, search_ms, drift_ms; //search 0.2s (200ms), drift 2s (2000ms)
    uint32_t rng; //random generator
} Game;

// Direction Index:       0   1   2   3
// Direction:            up right down left
static const int drow[4] = {-1, 0, 1, 0}, 
                 dcol[4] = {0, 1, 0, -1}; 

static uint32_t random(Game *g) {
    uint32_t x = g->rng;

    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;

    g->rng = x;
    return x;
}

static int IsInside(int row, int col) {
    return row >= 0 && row < N && col >= 0 && col < N;
}

API int rt_count(Game *g, int state) {
    int i, n = 0;

    for (i = 0; i < COUNT; i++) {
        n += g->people[i].state == state;
    }

    return n;
}

API int IsGameOver(Game *g) {
    return rt_count(g, 0) == 0; //no more survivors drifting
}

//Stars rating: 0 ☆☆☆, 1/3 ★☆☆, 2/3 = ★★☆, 3 = ★★★
API int get_stars(Game *g) {

    int rescued = rt_count(g, 1);

    if (rescued == COUNT) {
        return 3;
    }
    else if (rescued * 3 > COUNT * 2) {
        return 2;
    }
    else if (rescued * 3 > COUNT) {
        return 1;
    }
    return 0;
}

//Get current direction
API int get_current(Game *g) {
    return g->current;
}

//Get crash location
API int get_crash_row(Game *g) {
    return g->crash_r;
}

API int get_crash_col(Game *g) {
    return g->crash_c;
}

API Game *rt_new(uint32_t seed) {
    Game *g = calloc(1, sizeof(Game)); //Init Game struct to 0

    if (g == NULL) {
        return NULL;
    }

    g->rng = seed ? seed : 1; //Use 1 if seed = 0

    //Randomly assign crash location and direction
    g->crash_r = random(g) % N; //Row
    g->crash_c = random(g) % N; //Column
    g->current = random(g) % 4; //Direction: 0 = up, 1 = right, 2 = down, 3 = left

    //Randomly assign location
    for (int i = 0; i < COUNT; i++) {
        int row, col;
        int j;

        do {
            //Within 3 rows and columns of the crash
            row = g->crash_r + (int)(random(g) % 7) - 3;
            col = g->crash_c + (int)(random(g) % 7) - 3;

            if (!IsInside(row, col)) {
                continue;
            }

            //Check overlap
            for (j = 0; j < i; j++) {

                if (g->people[j].row == row && g->people[j].col == col) {
                    break;
                }
            }

            //No overlap, assign location
            //if j < i, Get new location
            if (j == i) {
                break;
            }
        } while (1);

        g->people[i].row = row;
        g->people[i].col = col;
    }

    return g;
}

static void rescue(Game *g) {

    if (g->search_ms == 0) {
        return;
    }

    for (int i = 0; i < COUNT; i++) {

        Survivor *s = &g->people[i];

        if (s->state == 0 && s->row == g->search_r && s->col == g->search_c) {

            //State = rescued
            s->state = 1;

            //Square's rescue count++
            g->rescued[s->row][s->col]++;
        }
    }
}

static void drift(Game *g) {

    for (int i = 0; i < COUNT; i++) {

        //Get current survivor
        Survivor *s = &g->people[i];

        //Skip (Rescued or Lost)
        if (s->state != 0) {
            continue;
        }

        int weights[4]; //Drift direction weights for up, right, down, left        
        int weight_total = 0;  //Total weights

        //Get drift direction
        //Weights: 50% current, 20% sideways, 10% opposite
        for (int d = 0; d < 4; d++) {
            int weight;

            if (d == g->current) {
                weight = 50;
            }
            //Opposite
            else if (d == (g->current + 2) % 4) {
                weight = 10;
            }
            //Sideways
            else {
                weight = 20;
            }

            //Get next square  
            int next_row = s->row + drow[d];
            int next_col = s->col + dcol[d];

            //Check inside the grid
            //Check rescued square
            if (IsInside(next_row, next_col) && g->rescued[next_row][next_col] > 0) {
                weight = 0;
            }
        
            weights[d] = weight;
            weight_total += weight;
        }

        if (weight_total == 0) {
            continue;
        }

        int roll = random(g) % weight_total;
        int direction;

        //Get drift direction
        for (direction = 0; direction < 4; direction++) {

            if (roll < weights[direction]) {
                break;
            }

            roll -= weights[direction];
        }

        //Drift once
        s->row += drow[direction];
        s->col += dcol[direction];

        //Lost
        if (!IsInside(s->row, s->col)) {
            s->state = 2;

            //Count loss
            int last_row = s->row - drow[direction];
            int last_col = s->col - dcol[direction];

            g->lost[last_row][last_col]++;
            g->lost_direction_count[last_row][last_col][direction]++;
        }
        //Search square
        else if (g->search_ms > 0 &&
                  s->row == g->search_r && s->col == g->search_c &&
                  g->rescued[s->row][s->col] == 0) {
            rescue(g);
        } 
    }
}

//Square's color state: 0 = ocean, 1 = searching, 2 = rescued
API int square_color(Game *g, int row, int col) {

    if (!IsInside(row, col)) {
        return -1;
    }

    if (g->rescued[row][col] > 0) {
        return 2;
    }

    if (g->search_ms > 0 && row == g->search_r && col == g->search_c) {
        return 1;
    }

    return 0;
}

//Survivor ID
API unsigned int rescued_survivor_ID(Game *g, int row, int col) {
    unsigned int rescued_ID = 0;
    if (!IsInside(row, col)) return 0;
    for (int id = 0; id < COUNT; id++) {
        const Survivor *person = &g->people[id];
        if (person->state == 1 && 
            person->row == row && 
            person->col == col) {
                
            rescued_ID |= 1u << id;
        }
    }
    return rescued_ID;
}

//Lost survivors
API int get_lost_survivors(Game *g, int row, int col) {

    if (!IsInside(row, col)) {
        return -1;
    }

    return g->lost[row][col];
}

//Lost direction 
API int get_lost_direction(Game *g, int row, int col, int direction) {
    if (!IsInside(row, col) || direction < 0 || direction >= 4) {
        return -1;
    }

    return g->lost_direction_count[row][col][direction];
}

API int IsReadytoSearch(Game *g, int row, int col) {

    if (!IsInside(row, col)) {
        return 0;
    }

    //Rescued square
    if (g->rescued[row][col] > 0) {
        return 0;
    }

    if (g->search_ms > 0) {
        return 0;
    }

    g->search_r = row;
    g->search_c = col;

    //200 milliseconds
    g->search_ms = 200;

    rescue(g);

    return 1;
}

API int IsReadytoDrift(Game *g){
    //2000 milliseconds
    return g->drift_ms >= 2000;
}

API void time_update(Game *g, int milliseconds) {
    while (milliseconds > 0) {
        
        //Time remaining
        int step = 2000 - g->drift_ms;

        if (milliseconds < step) {
            step = milliseconds;
        }

        //Count down searching time
        if (g->search_ms > step) {
            g->search_ms -= step;
        } else {
            g->search_ms = 0;
        }

        //Add to drift time
        g->drift_ms += step;

        milliseconds -= step;

        if (IsReadytoDrift(g)) {

            g->drift_ms -= 2000;

            drift(g);
        }
    }
}

API void rt_free(Game *g) {
    free(g);
}