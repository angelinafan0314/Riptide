
# Riptide 
### A Sea Rescue Simulation Game

## Introduction
Riptide is a sea rescue simulation game that simulates a search-and-rescue mission after an aircraft crash at sea.

Players search for survivors by clicking cells on a 12 × 12 ocean grid. Survivors drift across the ocean according to the direction of ocean currents and a weighted random walk algorithm.

The goal is to locate and rescue survivors before they drift out of the grid.

## Game Features

- **12 × 12 Ocean Grid:** Players search for survivors by clicking different coordinates.
- **Dynamic Ocean Currents:** Survivors move according to the direction of ocean currents.
- **Weighted Random Walk:** Survivors have different probabilities of moving in each direction.
  - With the current: 50%
  - Side directions: 20% each
  - Against the current: 10%
- **Real-time Movement:** Survivors drift every 2 seconds.
- **Search and Rescue:** Players can search ocean cells to rescue survivors.
- **Boundary Detection:** Survivors who drift outside the grid are marked as lost.
- **Visual Feedback:** Different colors and markers indicate search results and survivor locations.

## Development Environment

| Category | Technology |
|---|---|
| Programming Language | Python, C |
| Game Library | Pygame |
| Python-C Interface | ctypes |
| Compiler Output | riptide_engine.dll |


## System Architecture

The project uses Python and C together to separate the game interface from the core game logic.

- **main.py:** Handles the main game loop, user input, and graphical interface.
- **backend.py:** Connects Python with the C game engine through ctypes.
- **riptide.c:** Handles game logic, survivor movement, ocean currents, and rescue detection.

### How It Works

1. Python initializes the game window and ocean grid.
2. C randomly generates the aircraft crash location, ocean current direction, and survivor positions.
3. Survivors move every 2 seconds according to the weighted random walk algorithm.
4. Players click cells to search for survivors.
5. The C engine processes the search results and updates survivor states.
6. Python displays the updated game information.

## Controls

| Key / Action | Function |
|---|---|
| Left Mouse Click | Search an ocean cell |
| Space | Pause / Resume |
| R | Restart the game |

## Team Members

| Member | Student ID | Responsibilities |
|---|---|---|
| 黃宜婷 | 115503003 | Game interface, interaction, and testing |
| 胡清雅 | 115503501 | Core game development and integration testing |
| 陳子榆 | 115503502 | Game interface, interaction, and testing |
| 范語芸 | 115503508 | Core game development, interface, and integration |
| 林子棠 | 115503509 | Ocean current design and random walk algorithm |

## Project Structure

```text
Riptide/
├── main.py
├── backend.py
├── riptide.c
├── riptide_engine.dll
└── README.md
```

## References

- https://roadmap.sh/python/backend
- https://github.com/aneverovich/sea_battle_the_game
- https://www.pythonlearninggames.com/games/battleship-python/
- https://www.mooict.com/c-tutorial-create-a-simple-battle-ship-game-in-visual-studio/

## License

This project is developed for educational purposes.
