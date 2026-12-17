# Connect Four Game

## The Core Rules

1. **Players:** 2 players (traditionally Red and Yellow).
2. **Turns:** Strictly alternating.
3. **Gravity/Dropping:** When a player selects a column, their piece falls to the lowest empty row in that column.
4. **Winning Condition:** The first player to align 4 of their pieces in a row horizontally, vertically, or diagonally wins.
5. **The Board Size:** The standard Connect Four board is 7 columns wide and 6 rows tall.
6. **Invalid Moves:** If a player clicks a column that is already completely full, we ignore that input or prompt them to choose another column.
7. **Draw Condition:** If all 42 spaces (7x6) on the board are filled and neither player has connected four, the game is a draw (a tie).

## High-Level OOP Planning

I want to follow **SOLID** and **DRY** principles, so I need to separate my concerns.

1. **`Game` Class:** The referee. It holds the Board, tracks whose turn it is, checks for the win/draw conditions, and advances the turns.
2. **`Board` Class:** The game board. It holds the state of the board (a 2D array), provides methods to drop pieces, and checks for valid moves.
3. **`Player` Class:** Represents a player. It holds the player's color and can be extended for AI or human players.
4. **`Renderer` Class:** The visual layer. It takes the state of the Board and translates it into Pygame shapes/colors to draw on the screen.
5. **`Scene` (interface):** The contract every screen implements — lifecycle hooks, input handling, per-frame update, and drawing. Scenes never import or instantiate one another.
6. **`SceneManager` Class:** Owns the scene stack, performs navigation, and fires lifecycle hooks in stack order. Creates scenes through a factory keyed by `SceneId`.
7. **`App` Class:** The coordinator. Owns the `Renderer`, `SceneManager`, and `AppContext`, and runs the scene-agnostic main loop.
8. **`AppContext` Class:** Persistent data shared across scenes (player names, win counts, settings). Owned by `App` and injected into scenes so it survives scene creation and destruction.

## Scene Architecture (Screens)

The game is divided into screens: main menu, gameplay, results, and settings. Each screen is a **Scene** — a self-contained unit owning its own state, input handling, and drawing. Navigation is handled by a **SceneManager**, kept separate from the pygame shell so that rendering, navigation, and coordination remain distinct responsibilities.

### Scene Lifecycle

| Hook            | When it fires                       | Purpose                                                   |
| --------------- | ----------------------------------- | --------------------------------------------------------- |
| `on_enter`      | First time the scene becomes active | One-time setup (clear the board, start a fresh round)     |
| `on_pause`      | Another scene is pushed above it    | Suspend activity; preserve state                          |
| `on_resume`     | The scene above it is popped        | Re-activation without resetting state                     |
| `on_exit`       | The scene is removed from the stack | Teardown before destruction                               |
| `handle_event`  | Each incoming event, while active   | Translate input into scene actions or transition requests |
| `update(dt)`    | Each frame, while active            | Advance scene logic and animations                        |
| `draw(surface)` | Each frame, while visible           | Render the scene                                          |

One-time setup belongs in `on_enter`; re-activation belongs in `on_resume`. Combining them causes a return from an overlay to restart the round.

### Navigation Rules

1. **`push(screen)`** — place a scene on top. The scene beneath receives `on_pause` and stays alive.
2. **`pop()`** — remove the top scene (`on_exit`), then `on_resume` the scene beneath.
3. **`replace(screen)`** — swap the top scene: `on_exit` the old, `on_enter` the new. Used for lateral navigation.
4. **`pop_to(screen)`** — unwind to a target scene, firing `on_exit` on each removed scene in top-down order.
5. Lifecycle hooks always fire in stack order. A scene is never removed from the middle of the stack.
6. Scenes are constructed by the manager's factory, keyed by the `SceneId` enum. Duplicate scenes are prevented by choosing the correct operation, never by searching for and destroying an existing instance.
7. Popping an empty stack or stack with exactly one scene is a no-op.

### Visibility & Input Policy

Each scene declares itself an **overlay** (the scene beneath keeps drawing, e.g. a pause panel). Only the top scene receives input and updates.

### Main Loop

The loop lives once, in `App`, and knows nothing about any specific scene:

pump events → forward to the active scene → update the active scene → draw visible scenes → present → tick the clock.

### Transition Map

- Menu → Game (`push` or `replace`)
- Game → Result (`push`, carrying the outcome)
- Result → Game (replay) or Menu
- Menu ↔ Settings (`push` / `pop`)
**SceneManager is its own class in its own module, owned by `App` via composition.** It does not live inside `Renderer`, and `Renderer` does not "take a scene and handle it." That would re-couple the pygame shell to the scene contract. Here's the clean split.

### Ownership graph

```planetext
main.py → App
App owns:
  ├─ Renderer        (pygame shell: window, clock, event pump, present)
  ├─ SceneManager    (stack, lifecycle, factories, dispatch)
  └─ AppContext     (names, scores, settings)
SceneManager owns: stack of Scenes
Scene owns: its view objects (BoardView, …) + screen-flow logic
```

### What each piece actually does

| Component        | Responsibility                                                                                | Does NOT do                                  |
| ---------------- | --------------------------------------------------------------------------------------------- | -------------------------------------------- |
| **App**          | owns the loop, wires dependencies, decides quit                                               | scene logic, drawing, pygame calls directly  |
| **SceneManager** | stack + lifecycle + `handle_event`/`update`/`draw` **dispatch to the active scene**           | pygame, window, clock                        |
| **Renderer**     | `pygame.init`, window/caption, pump pygame→`GameEvent`, `tick()→dt`, clear/present, `close()` | scene update, scene dispatch, board geometry |
| **Scene**        | screen flow, interprets input, composes views, delegates rules                                | raw pygame window/event pump                 |

So `Renderer` is the **pygame adapter**. `App` + `SceneManager` handle scenes. `Renderer` never calls `scene.update` or `scene.handle_event`.

## Connect Four - Development Checklist

### 1. `Player` Class (Identity & State)

- [x] Create the `Player` class to hold player attributes (e.g., `name`, `color`, `piece_symbol`).
- [x] Ensure the design is flexible enough to later support AI or Human players without breaking the code.

### 2. `Board` Class (Core Logic & State)

- [x] Initialize the 7x6 grid (a 2D list/array) representing the empty board.
- [x] Implement a method to **drop a piece** into a specific column (handling the "gravity" to find the lowest empty row).
- [x] Implement a method to **check if a column is full** (to validate moves).
- [x] Implement a method to **check if the entire board is full** (to determine a draw).
- [x] Implement a method to **check for a win condition** (checking horizontal, vertical, and both diagonals for 4 in a row). We need to use `DFS` algorism to detect the winning condition, note that the board was win-free before any move happend, so we need only to check `DFS` for last move happend, and this is more effective.

### 3. `Renderer` Class (Visuals & UI)

- [x] Set up the Pygame display, window size, and define color constants (Red, Yellow, Board Blue, Background).
- [x] Implement a method to **draw the board grid** and background.
- [x] Implement a method to **draw the pieces** (circles) by reading the state from the `Board` class.
- [x] Implement end-game screens (displaying "Player X Wins!" or "Draw!" and a prompt to restart).
- [x] Implement UI feedback (e.g., highlighting the column the mouse is hovering over, showing whose turn it is).

### 4. `Scene` Interface & Concrete Scenes

- [x] Define the `Scene` contract: `on_enter`, `on_pause`, `on_resume`, `on_exit`, `handle_event`, `update(dt)`, `draw(surface)`.
- [x] Add a `SceneId` enum identifying each scene.
- [x] Add an overlay/opaque flag so the manager knows what to draw beneath.
- [x] Move the current gameplay logic and `BoardView` into `GameScene`.
- [x] Implement `MenuScene` (start game, open settings, quit).
- [x] Implement `ResultScene` (winner or draw, play again, back to menu).
- [ ] Implement `SettingsScene` (player names, colors) if time allows.

### 5. `SceneManager` Class (Navigation & Lifecycle)

- [x] Hold the scene stack and a factory mapping `SceneId` to a scene constructor.
- [x] Implement `push`, `pop`, `replace`, and `pop_to`.
- [x] Fire lifecycle hooks in stack order; never remove from the middle.
- [x] Route events, updates, and drawing according to the visibility and input policy.
- [x] Guard against popping an empty stack.

### 7. `App` Shell & `AppContext`

- [x] Extract the main loop into `App`, free of any specific scene.
- [x] Make `Renderer` scene-agnostic: remove its `Board` reference.
- [x] Create `AppContext` for player names, win counts, and settings; inject it into scenes.
- [x] Wire the transition map (menu → game → result → menu / replay).
- [x] Reset a round via `Board.clear()` in `GameScene.on_enter`, not by replacing the board object.
- [x] Keep win counts in `AppContext` so they survive scene changes; reset them only on explicit request.
