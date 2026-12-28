from graphics import *
import math
import random
import tkinter

# Constants
TILE_SIZE = 40
GRID_SIZE = 20
MARGIN = 1
WINSIZE = TILE_SIZE * GRID_SIZE
win = GraphWin("Culminating Assignment", WIN_SIZE, WIN_SIZE)

# Map
def generate_map():
  newGraph = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
  roomAnchors = []
  def bsp_split(r, c, w, h, depth):
    if depth > 4 or w < 7 or h < 7:
      roomR = r + MARGIN
      roomC = c + MARGIN
      roomW = w - 2 * MARGIN
      roomH = h - 2 * MARGIN
      if roomW > 0 and roomH > 0:
        for rr in range(roomR, roomR + roomH):
          for cc in range(roomC, roomC + roomW):
            if 0 <= rr < GRID_SIZE and 0 <= cc < GRID_SIZE:
              newGraph[rr][cc] = 1     
        anchorR = random.randint(roomR, roomR + roomH-1)
        anchorC = random.randint(roomC, roomC + roomW-1)
        roomAnchors.append((anchorR, anchorC))
      return
    if w > h: # Split vertically
      splitPos = random.randint(c + 3, c + w - 3)
      bsp_split(r, c, splitPos - c, h, depth + 1)
      bsp_split(r, splitPos, w - (splitPos - c), h, depth + 1)
    else: # Split horizontally
      splitPos = random.randint(r + 3, r + h - 3)
      bsp_split(r, c, w, splitPos - r, depth + 1)
      bsp_split(splitPos, c, w, h - (splitPos - r), depth + 1)
  bsp_split(0, 0, GRID_SIZE, GRID_SIZE, 0)
  noiseWallChance = 0.25
  noiseHoleChance = 0.15
  noiseGrassChance = 0.35
  checks = [(0, 1), (1, 0), (-1, 0), (0, -1)]
  for r in range(1, GRID_SIZE-1):
    for c in range(1, GRID_SIZE-1):
      if newGraph[r][c] == 0:
        neighborsHaveRoad = any(0 <= r + dr < GRID_SIZE and 0 <= c + dc < GRID_SIZE and newGraph[r + dr][c + dc] == 1 for dr, dc in checks)
        if neighborsHaveRoad:
          rand = random.random()
          if rand < noiseWallChance:
            newGraph[r][c] = 1
          elif rand < noiseWallChance + noiseGrassChance:
            newGraph[r][c] = 2
      elif newGraph[r][c] == 1:
        neighborsHaveNonRoad = any(0 <= r + dr < GRID_SIZE and 0 <= c + dc < GRID_SIZE and newGraph[r + dr][c + dc] != 1 for dr, dc in checks)
        if neighborsHaveNonRoad and random.random() <= noiseHoleChance:
          newGraph[r][c] = 0
  centerR = GRID_SIZE // 2
  centerC = GRID_SIZE // 2
  roomAnchors.sort(key = lambda p: math.atan2(p[0] - centerR, p[1] - centerC))
  numAnchors = len(roomAnchors)
  for i in range(numAnchors):
    r1, c1 = roomAnchors[i]
    r2, c2 = roomAnchors[(i + 1) % numAnchors]
    if random.random() < 0.5:
      step = 1 if c2 > c1 else -1
      for cc in range(c1, c2 + step， step):
        newGraph[r1][cc] = 1
      step = 1 if r2 > r1 else -1
      for rr in range(r1, r2 + step, step):
        newGraph[rr][c2] = 1
    else:
      step = 1 if r2 > r1 else -1
      for rr in range(r1, r2 + step, step):
        newGraph[rr][c1] = 1
      step = 1 if c2 > c1 else -1
      for cc in range(c1, c2 + step, step):
        newGraph[r2][cc] = 1
  for i in range(GRID_SIZE):
    newGraph[0][i] = 0
    newGraph[GRID_SIZE-1][i] = 0
    newGraph[i][0] = 0
    newGraph[i][GRID_SIZE-1] = 0
  return newGraph
      
    
      
    
