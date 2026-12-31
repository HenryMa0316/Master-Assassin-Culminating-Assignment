from graphics import *
from collections import deque
import math
import random
import tkinter
import time
import tkinter
import heapq

# Constants
TILE_SIZE = 40
GRID_SIZE = 20
SAFE_ZONE = 5
noiseWallChance = 0.25
noiseHoleChance = 0.15
noiseGrassChance = 0.35
MARGIN = 1
WIN_SIZE = TILE_SIZE * GRID_SIZE
checks = [(0, 1), (1, 0), (-1, 0), (0, -1)]
COLOR_MAP = {0: "black", 1: "#808080", 2: "#2E8B57"}
SPEED = 2

# Map
def _bsp_split(graph, anchors, r, c, w, h, depth):
  if depth > 4 or w < 7 or h < 7:
    roomR, roomC, roomW, roomH = r + MARGIN, c + MARGIN, w - 2 * MARGIN, h - 2 * MARGIN
    if roomW > 0 and roomH > 0:
      for rr in range(roomR, roomR + roomH):
        for cc in range(roomC, roomC + roomW):
          if 0 <= rr < GRID_SIZE and 0 <= cc < GRID_SIZE:
            graph[rr][cc] = 1     
      anchorR, anchorC = random.randint(roomR, roomR + roomH-1), random.randint(roomC, roomC + roomW-1)
      anchors.append((anchorR, anchorC))
    return
  if w > h: # Split vertically
    splitPos = random.randint(c + 3, c + w - 3)
    _bsp_split(graph, anchors, r, c, splitPos - c, h, depth + 1)
    _bsp_split(graph, anchors, r, splitPos, w - (splitPos - c), h, depth + 1)
  else: # Split horizontally
    splitPos = random.randint(r + 3, r + h - 3)
    _bsp_split(graph, anchors, r, c, w, splitPos - r, depth + 1)
    _bsp_split(graph, anchors, splitPos, c, w, h - (splitPos - r), depth + 1)

def bsp_partition(graph, anchors):
  _bsp_split(graph, anchors, 0, 0, GRID_SIZE, GRID_SIZE, 0)

def apply_noise(graph):
  for r in range(1, GRID_SIZE-1):
    for c in range(1, GRID_SIZE-1):
      if graph[r][c] == 0:
        neighborsHaveRoad = any(0 <= r + dr < GRID_SIZE and 0 <= c + dc < GRID_SIZE and graph[r + dr][c + dc] == 1 for dr, dc in checks)
        if neighborsHaveRoad:
          rand = random.random()
          if rand < noiseWallChance: graph[r][c] = 1
          elif rand < noiseWallChance + noiseGrassChance: graph[r][c] = 2
      elif graph[r][c] == 1:
        neighborsHaveNonRoad = any(0 <= r + dr < GRID_SIZE and 0 <= c + dc < GRID_SIZE and graph[r + dr][c + dc] != 1 for dr, dc in checks)
        if neighborsHaveNonRoad and random.random() <= noiseHoleChance: graph[r][c] = 0

def connect_rooms(graph, anchors):
  if not anchors: return
  centerR, centerC = GRID_SIZE // 2, GRID_SIZE // 2
  anchors.sort(key = lambda p: math.atan2(p[0] - centerR, p[1] - centerC))
  numAnchors = len(anchors)
  for i in range(numAnchors):
    r1, c1 = anchors[i]
    r2, c2 = anchors[(i + 1) % numAnchors]
    if random.random() < 0.5:
      step = 1 if c2 > c1 else -1
      for cc in range(c1, c2 + step, step): graph[r1][cc] = 1
      step = 1 if r2 > r1 else -1
      for rr in range(r1, r2 + step, step): graph[rr][c2] = 1
    else:
      step = 1 if r2 > r1 else -1
      for rr in range(r1, r2 + step, step): graph[rr][c1] = 1
      step = 1 if c2 > c1 else -1
      for cc in range(c1, c2 + step, step): graph[r2][cc] = 1

def is_reachable(graph, start, end):
  queue = deque([start])
  visited = {start}
  while queue:
    r, c = queue.popleft()
    if (r, c) == end: return True
    for dr, dc in checks:
      nr, nc = r + dr, c + dc
      if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and graph[nr][nc] != 0 and (nr, nc) not in visited:
        if (nr, nc) == end: return True
        visited.add((nr, nc))
        queue.append((nr, nc))
  return False

def find_player_spawn(graph):
  candidates = []
  for r in range(1, SAFE_ZONE):
    for c in range(1, SAFE_ZONE):
      if graph[r][c] != 0:
        score = 100
        for dr, dc in checks:
          nr, nc = r + dr, c + dc
          if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
            if graph[nr][nc] == 0: score += 20
            elif graph[nr][nc] == 2: score += 10
        candidates.append((score, r, c))
  candidates.sort(reverse = True)
  targetR, targetC = GRID_SIZE - 2, GRID_SIZE - 2
  while targetR > 0 and targetC > 0:
    if graph[targetR][targetC] != 0:
      break
    targetR -= 1
    targetC -= 1
  target = (targetR, targetC)
  for score, r, c in candidates:
    if is_reachable(graph, (r, c), target):
      return (r, c)
  return (1, 1)
        
def generate_map():
  newGraph = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
  roomAnchors = []
  bsp_partition(newGraph, roomAnchors)
  apply_noise(newGraph)
  connect_rooms(newGraph, roomAnchors)
  for i in range(GRID_SIZE):
    newGraph[0][i] = newGraph[GRID_SIZE-1][i] = 0
    newGraph[i][0] = newGraph[i][GRID_SIZE-1] = 0
  player_spawn = find_player_spawn(newGraph)
  return (newGraph, player_spawn)

def bfs_path(graph, start, end):
  queue = deque([(start, [start])])
  visited = {start}
  while queue:
    (r, c), path = queue.popleft()
    if (r, c) == end: return path[1:]
    for dr, dc in checks:
      nr, nc = r + dr, c + dc
      if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and graph[nr][nc] != 0 and (nr, nc) not in visited:
        visited.add((nr, nc))
        queue.append(((nr, nc), path + [(nr, nc)]))
  return None

def a_star_path(graph, start, end):
  queue = [(0, start, [start])]
  visited = {start}
  while queue:
    f, (r, c), path = heapq.heappop(queue)
    if (r, c) == end:
      return path[1:]
    for dr, dc in checks:
      nr, nc = r + dr, c + dc
      if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and graph[nr][nc] != 0 and (nr, nc) not in visited:
        visited.add((nr, nc))
        g = len(path)
        h = abs(nr - end[0]) + abs(nc - end[1])
        heapq.heappush(queue, (g + h, (nr, nc), path + [(nr, nc)]))
  return None

def find_reachable_point(graph, start):
  candidates = []
  for r in range(1, GRID_SIZE - 1):
    for c in range(1, GRID_SIZE - 1):
      if graph[r][c] != 0:
        candidates.append((r, c))
  random.shuffle(candidates)
  for point in candidates:
    if point == start:
      continue
    if bfs_path(graph, point, start):
      return point
  return start

class Player:
  def __init__(self, r, c, win):
    self.r = r
    self.c = c
    self.win = win
    self.graph = graph
    self.px = c * TILE_SIZE + TILE_SIZE // 2
    self.py = r * TILE_SIZE + TILE_SIZE // 2
    self.object = Circle(Point(self.px, self.py), TILE_SIZE // 3)
    self.object.setFill("red"); self.object.draw(win)
    self.targetRect = None
    self.path = []
    self.stepIndex = 0
    self.pendingTarget = None
  def static_target_path(self, targetR, targetC):
    self.pendingTarget = (targetR, targetC)
    if self.targetRect: self.targetRect.undraw()
    tx, ty = targetC * TILE_SIZE, targetR * TILE_SIZE
    self.targetRect = Rectangle(Point(tx, ty), Point(tx + TILE_SIZE, ty + TILE_SIZE))
    self.targetRect.setFill("blue"); self.targetRect.draw(self.win)
  def _start_new_path(self):
    tr, tc = self.pendingTarget
    self.pendingTarget = None
    path = bfs_path(self.graph, (self.r, self.c), (tr, tc))
    if path:
      self.path = path
      self.stepIndex = 0
    else:
      if self.targetRect: self.targetRect.undraw(); self.targetRect = None
  def movement(self):
    if not self.path or self.stepIndex >= len(self.path):
      if self.pendingTarget:
        tr, tc = self.pendingTarget
        self.pendingTarget = None
        path = bfs_path(self.graph, (self.r, self.c), (tr, tc))
        if path:
          self.path = path
          self.stepIndex = 0
        else:
          if self.targetRect:
            self.targetRect.undraw()
            self.targetRect = None
      return
    nr, nc = self.path[self.stepIndex]
    targetPX = nc * TILE_SIZE + TILE_SIZE // 2
    targetPY = nr * TILE_SIZE + TILE_SIZE // 2
    dx = targetPX - self.px
    dy = targetPY - self.py
    if abs(dx) < 1 and abs(dy) < 1:
      self.object.undraw()
      self.object.draw(win)
      curCenter = self.object.getCenter()
      fixX = targetPX - curCenter.getX()
      fixY = targetPY - curCenter.getY()
      self.object.move(fixX, fixY)
      self.px, self.py = targetPX, targetPY
      self.r, self.c = nr, nc
      self.stepIndex += 1
      if self.pendingTarget:
        self._start_new_path()
    else:
      if abs(dx) >= 1:
        moveDist = min(abs(dx), SPEED)
        move = moveDist if dx > 0 else -moveDist
        self.object.move(move, 0)
        self.px += move
      elif abs(dy) >= 1:
        moveDist = min(abs(dy), SPEED)
        move = moveDist if dy > 0 else -moveDist
        self.object.move(0, move)
        self.py += move

class Enemy:
  def __init__(self, r, c, win, graph, difficulty):
    self.r = r
    self.c = c
    self.win = win
    self.graph = graph
    self.px = c * TILE_SIZE + TILE_SIZE // 2
    self.py = r * TILE_SIZE + TILE_SIZE // 2
    self.object = Circle(Point(self.px, self.py), TILE_SIZE // 3)
    self.object.setFill("#00008B"); self.object.draw(win)
    self.targetRect = None
    self.path = []
    self.stepIndex = 0
    self.speed = 1.5
    self.state = "patrol"
    self.facing = 2
    self.prevR, self.prevC = r, c
    self.alertLevel = 0
    self.difficulty = difficulty
    pointA = (r, c)
    pointB = self._find_safe_patrol_point(pointA)
    self.patrolPoint = [pointA, pointB]
    self.curPatrolIdx = 0
    self.visionCone = []
    self.lastR = None
    self.lastC = None
    self.lastFacing = None
    self.lastConeColor = None
    if difficulty == "easy":
      self.speed = 1
      self.maxAlert = 100
    else:
      self.speed = 1.8
      self.maxAlert = 60
    self.set_new_target(pointB[0], pointB[1])
    self.visionOffsets = {
        0: [(-1, 0), (-2, 0), (-3, 0), (-1, 1), (-1, -1)],
        2: [(1, 0), (2, 0), (3, 0), (1, -1), (1, 1)],
        3: [(0, -1), (0, -2), (0, -3), (-1, -1), (1, -1)], 
        1: [(0, 1), (0, 2), (0, 3), (-1, 1), (1, 1)]
    }
  def _find_safe_patrol_point(self, start):
    candidates = []
    for r in range(1, GRID_SIZE - 1):
      for c in range(1, GRID_SIZE - 1):
        if self.graph[r][c] != 0:
          candidates.append((r, c))
    random.shuffle(candidates)
    for p in candidates:
      if p == start: continue
      if bfs_path(self.graph, start, p):
        return p
    return start
  def update_facing(self):
    if self.r < self.prevR: self.facing = 0
    elif self.r > self.prevR: self.facing = 2
    elif self.c < self.prevC: self.facing = 3
    elif self.c > self.prevC: self.facing = 1
    self.prevR, self.prevC = self.r, self.c
  def is_visible(self, dr, dc):
    steps = max(abs(dr), abs(dc))
    if steps == 0: return True
    for i in range(1, steps + 1):
      checkR = int(self.r + dr * (i / steps))
      checkC = int(self.c + dc * (i / steps))
      if not (0 <= checkR < GRID_SIZE and 0 <= checkC < GRID_SIZE):
        return False
      if self.graph[checkR][checkC] == 0:
        return False
    return True
  def draw_vision_cone(self):
    if self.maxAlert <= self.alertLevel:
        coneColor = "#FF6666"
    elif self.alertLevel > 50:
        coneColor = "#FFFF99"
    else:
        coneColor = "green"
    if (self.lastR == self.r and self.lastC == self.c and
        self.lastFacing == self.facing and self.lastConeColor == coneColor):
      return
    self.lastR = self.r
    self.lastC = self.c
    self.lastFacing = self.facing
    self.lastConeColor = coneColor
    for shape in self.visionCone:
      shape.undraw()
    self.visionCone = []
    offsets = self.visionOffsets[self.facing]
    for dr, dc in offsets:
      if self.is_visible(dr, dc):
        tr, tc = self.r + dr, self.c + dc
        if 0 <= tr < GRID_SIZE and 0 <= tc < GRID_SIZE and self.graph[tr][tc] != 0:
          x1 = tc * TILE_SIZE
          y1 = tr * TILE_SIZE
          rect = Rectangle(Point(x1, y1), Point(x1 + TILE_SIZE, y1 + TILE_SIZE))
          rect.setFill(coneColor); rect.draw(self.win)
          self.visionCone.append(rect)
    self.object.undraw()
    self.object.draw(self.win)
  def in_vision_cone(self, player):
    dr = player.r - self.r
    dc = player.c - self.c
    validOffsets = self.visionOffsets[self.facing]
    if (dr, dc) not in validOffsets: return False
    return self.is_visible(dr, dc)
  def update_ai(self, player):
    self.update_facing()
    self.draw_vision_cone()
    if self.in_vision_cone(player):
      self.alertLevel += 5
    else:
      self.alertLevel -= 2
    self.alertLevel = max(0, min(100, self.alertLevel))
    if self.alertLevel >= self.maxAlert:
      self.state = "chase"
    elif self.state == "chase" and self.alertLevel < 50:
      self.state = "patrol"
      self.path = []
    if self.state == "chase":
      if not self.path or self.stepIndex >= len(self.path):
        self.set_new_target(player.r, player.c)
    else:
      if not self.path or self.stepIndex >= len(self.path):
        self.curPatrolIdx = 1 - self.curPatrolIdx
        target = self.patrolPoint[self.curPatrolIdx]
        self.set_new_target(target[0], target[1])
  def set_new_target(self, targetR, targetC):
    path = bfs_path(self.graph, (self.r, self.c), (targetR, targetC))
    if path:
      self.path = path
      self.stepIndex = 0
  def movement(self):
    if not self.path or self.stepIndex >= len(self.path): return
    nr, nc = self.path[self.stepIndex]
    targetPX = nc * TILE_SIZE + TILE_SIZE // 2
    targetPY = nr * TILE_SIZE + TILE_SIZE // 2
    dx = targetPX - self.px
    dy = targetPY - self.py
    if abs(dx) < 1 and abs(dy) < 1:
      self.object.undraw()
      self.object.draw(self.win)
      curCenter = self.object.getCenter()
      self.object.move(targetPX - curCenter.getX(), targetPY - curCenter.getY())
      self.r, self.c = nr, nc
      self.update_facing()
      self.px, self.py = targetPX, targetPY
      self.stepIndex += 1
    else:
      if abs(dx) >= 1:
        moveDist = min(abs(dx), self.speed)
        move = moveDist if dx > 0 else -moveDist
        self.object.move(move, 0)
        self.px += move
      elif abs(dy) >= 1:
        moveDist = min(abs(dy), self.speed)
        move = moveDist if dy > 0 else -moveDist
        self.object.move(0, move)
        self.py += move

class Hover:
  def __init__(self, win, graph):
    self.win = win
    self.graph = graph
    self.lastPos = None
    self.hover = Rectangle(Point(-9999, -9999), Point(-9999 + TILE_SIZE, -9999 + TILE_SIZE))
    self.hover.setFill("light blue"); self.hover.draw(win)
    canvas = None
    for widget in win.master.winfo_children():
      if isinstance(widget, tkinter.Canvas):
        canvas = widget
        break
    if not canvas:
        return
    canvas.bind('<Motion>', self.on_mouse_moving)
  def on_mouse_moving(self, event):
    c = int(event.x // TILE_SIZE)
    r = int(event.y // TILE_SIZE)
    if not (0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE and self.graph[r][c] != 0):
      if self.lastPos:
        self.hover.move(-9999, -9999)
        self.lastPos = None
      return
    cur = (r, c)
    if cur == self.lastPos:
      return
    px, py = c * TILE_SIZE, r * TILE_SIZE
    curX, curY = self.hover.getP1().getX(), self.hover.getP1().getY()
    dx, dy = px - curX, py - curY
    self.hover.move(dx, dy)
    self.lastPos = cur

def render_map(graph, spawn):
  win = GraphWin("Culminating Assignment", WIN_SIZE, WIN_SIZE)
  for r in range(GRID_SIZE):
    for c in range(GRID_SIZE):
      tileType = graph[r][c]
      color = COLOR_MAP[tileType]
      x1, y1 =  c * TILE_SIZE, r * TILE_SIZE
      x2, y2 =  x1 + TILE_SIZE, y1 + TILE_SIZE
      rect = Rectangle(Point(x1, y1), Point(x2, y2))
      rect.setFill(color); rect.draw(win)
  pr, pc = spawn
  player = Player(pr, pc, win)
  enemy = Enemy(GRID_SIZE - 3, GRID_SIZE - 3, win, graph, difficulty = "easy")
  hoverManager = Hover(win, graph)
  return win, player, enemy

graph, pos = generate_map()
win, player, enemy = render_map(graph, pos)
while True:
  click = win.checkMouse()
  if click:
    tc = int(click.getX() // TILE_SIZE)
    tr = int(click.getY() // TILE_SIZE)
    if 0 <= tr < GRID_SIZE and 0 <= tc < GRID_SIZE:
        if graph[tr][tc] != 0:
            player.static_target_path(tr, tc)
  player.movement()
  enemy.update_ai(player)
  enemy.movement()
  dist = math.sqrt((player.r - enemy.r)**2 + (player.c - enemy.c)**2)
  if dist < 1:
    print("You are caught")
    break
  time.sleep(0.01)
    
