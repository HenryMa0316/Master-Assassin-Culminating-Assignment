## 1. Map Generation & Rendering
- **Input**: Selected map style (0-2), difficulty (hard or easy), and rotation angle (0, 90, 180, 270).
- **Process**:
    1. Load base 2D array data for the selected style.
    2. Rotate both the 2D array and the background PNG image synchronously.
    3. Iterate through the rotated grid:
        - If cell == WALL: Draw wall image or black rectangle.
        - If cell == GRASS: Draw grass image or green rectangle.
        - If cell == ROAD: Draw road image or light gray rectangle.

## 2. Player Movement & Pathfinding
- Decouple visual rendering from logical pathfinding to ensure smooth animation.
- **1: Normal Movement (Clicking Empty Tile)**
    - Trigger: Mouse click on a valid non-enemy tile.
    - Process:
        1. Convert pixel coordinates to grid coordinates (gx, gy).
        2. Run `bfsFindPath(currentPos, targetPos, gridData)`.
        3. Visualize the path with semi-transparent gray highlights.
        4. Push the entire path into `player.pathQueue`.
        5. In the update loop: Pop next coordinate; move logically; interpolate visually via Lerp.
- **2: Predictive Dynamic Tracking (Clicking Enemy)**
    - Trigger: Mouse click on an enemy tile.
    - Initialization:
        1. Record `enemy.lastMoveVector`; compute `predictedTarget = enemy.pos + vector * 2`.
        2. Run `bfsFindPath(player.pos, predictedTarget, gridData)`.
        3. Store path in `player.pathQueue`; set `isTracking = True`.
    - Runtime Update Loop:
        1. IF `isTracking`:
            - Compute `currentPrediction = enemy.pos + enemy.lastMoveVector * 2`.
            - IF distance(next_queue_tile, current_prediction) > TOLERANCE:
                → Silent Repath: `bfsFindPath(player.currentPos, enemy.currentPos, gridData)`.
                → IF new_path exists: Seamlessly replace `player.pathQueue`.
                → ELSE: Abort tracking; display "Target Lost".
        2. Visual Smoothing (Decoupled from Logic):
            - `visualPos = lerp(visualPos, nextQueuePixelPos, 0.3)`.
            - `player.shape.setCenter(visualPos)`.
    - Kill Trigger:
        - IF distance(`player.visual_pos`, `enemy.pos`) < KILLTTHRESHOLD:
            → Eliminate enemy; deduct energy; stop tracking.

## 3. Enemy State Machine
- **States**: PATROL, CHASE, ALERT
- **PATROL Logic**:
    - Move between predefined waypoints in a loop (generated each game randomly; validated by BFS for reachability).
    - Calculate vision tiles (5 specific tiles based on facing direction).
    - Draw BLUE translucent rectangles for vision areas.
- **CHASE Logic (Triggered when player detected)**:
    - Change vision rectangles' color to RED (permanent memory of detection).
    - **Difficulty-Based Pursuit Strategy**:
        - IF difficulty == "EASY":
            - **Direct Follow (Greedy Movement)**:
                - Calculate Manhattan distance to player's current grid tile.
                - Attempt to move one step towards the player along the primary axis.
                - *Safety Check*: IF target tile is WALL → attempt secondary axis OR remain idle. (Never clip through walls).
                - *Note: Creates predictable, blockable tracking behavior.*
        - ELSE IF difficulty == "HARD":
            - **Dynamic Path Caching (Approximate Following)**:
                1. Increment `pathUpdateTimer` every frame.
                2. Determine if recalculation is needed (OR condition):
                    - Timer exceeds threshold (every 0.75s / ~15 frames).
                    - Player has moved to a different grid tile since last calculation.
                    - Current cached path is fully traversed (empty list).
                3. IF recalculation is needed:
                    - Run BFS from enemy position to player's CURRENT grid coordinate.
                    - Store result in `chasePath` cache; reset timer.
                4. Move enemy one step along the CACHED path (do NOT calculate a new path this frame).
    - Shoot a bullet every 0.5s if line-of-sight is maintained AND the player is not stealthed.
- **Trap Check (Skill Interaction)**:
    - Before moving, check if the current grid position exists in the `activeTraps` list.
    - IF yes: Eliminate enemy AND remove trap from list (trap consumed); skip movement this frame.

## 4. Skill System (Active Resource Management)
- **Core Mechanic**: Skills are NOT on cooldown. Instead, an "Energy Bar" regenerates continuously over time. The player must strategically decide WHEN to spend accumulated energy.
- **Energy Regeneration**:
    - Gain +1 energy point every fixed interval.
    - Cap at MAX_ENERGY (100 points = full bar).
    - UI: Blue bar width = `(current_energy / MAX_ENERGY) * max_width`.
- **Skill 1: Stealth (Cost: 60 Energy)**
    - IF current_energy >= 60 AND player clicks stealth button:
        - Deduct 60 energy immediately.
        - Set `is_stealthed = True` for 5 seconds.
        - Ignore all enemy vision checks during the duration.
- **Skill 2: Ranged Attack (Cost: 30 Energy)**
    - IF current_energy >= 30 AND player clicks a valid target within 3-tile Manhattan distance:
        - Deduct 30 energy.
        - Eliminate targeted enemy instantly.
- **Skill 3: Place Trap (Cost: 20 Energy per trap)**
    - IF current_energy >= 20 AND traps_placed < 3 AND player clicks a valid empty tile:
        - Deduct 20 energy.
        - Add tile coordinate to `activeTraps` list.
        - Draw trap icon; increment `trapsPlaced` counter.

## 5. Main Game Loop (State Machine)
```text
WHILE game_is_running:
    GET mouse_click AND key_press
    
    IF state == MENU:
        HANDLE Play/Quit button clicks
        
    ELSE IF state == GAME:
        UPDATE player:
            - Move along pathQueue (with Lerp smoothing)
            - Regenerate energy (+1 per frame, cap at MAX_ENERGY)
            - Handle ranged attack input -> deduct energy & eliminate if valid
            
        FOR EACH enemy IN active_enemies_list:
            UPDATE state (patrol/chase/approximate-follow)
            CHECK vision -> SHOOT if applicable AND !stealthed
            CHECK traps -> DIE if triggered (remove from list)
            
        UPDATE bullets:
            - Move via velocity vector
            - Collision check with player -> deduct HP if hit
            
        WIN/LOSS CHECK:
            IF player.hp <= 0: SET state = GAME_OVER_LOSE
            IF LENGTH(active_enemies_list) == 0: SET state = GAME_OVER_WIN
            
    ELSE IF state == GAME_OVER:
        DISPLAY result screen ("All Targets Eliminated" vs "KIA")
        WAIT for "Play Again" or "Quit" input
        
    SLEEP(0.05) // Control frame rate (~20 FPS)
