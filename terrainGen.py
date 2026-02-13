from rich.console import Console
from rich.text import Text
from itertools import chain
import time
import math
import random
from perlin_noise import PerlinNoise


def genTerrain(seed):
    #process seed
    if seed == "random":
        seed = time.time_ns()
    
    seed = abs(int(seed))
    if(seed > 999999999999):
        seed = seed % 999999999999
    if(seed == 0):
        seed = 1

    print(seed)
    #Get base terrain values
    noise = PerlinNoise(octaves=6, seed=seed)
    random.seed(seed)
    tW, tH = 88,88
    roughZoom = 3
    mtnZoom = 0.25
    mtnPercent = 10
    wtrPercent = 30
    riverPercentMtn = 3
    riverPercentGrass = 0.3
    riverIter = 30


    rough = [
        [(noise([(i/tW)*roughZoom, (j/tH)*roughZoom]) * 0.2) for j in range(tW)] # Multiplied by 0.2
        for i in range(tH)
    ]

    
    mountains = [
        [(noise([(i/tW)*mtnZoom*2, (j/tH)*mtnZoom*2])*1.1) for j in range(tW)]
        for i in range(tH)
    ]

    terrain = [
        [rough[i][j] + mountains[i][j] for j in range(tW)]
        for i in range(tH)
    ]

    terrain1D = list(chain.from_iterable(terrain))
    terrain1D.sort()

    waterIndex = int(len(terrain1D) * (wtrPercent / 100))
    mtnIndex = int(len(terrain1D) * (1 - (mtnPercent / 100)))
    waterIndex = max(0, min(waterIndex, len(terrain1D) - 1))
    mtnIndex = max(0, min(mtnIndex, len(terrain1D) - 1))

    water_threshold = terrain1D[waterIndex]
    mtn_threshold = terrain1D[mtnIndex]

    water_threshold = int((water_threshold + 1) * 127.5)
    mtn_threshold = int((mtn_threshold + 1) * 127.5)
    


    #process into colors
    def noise_to_color(value):
        # FIX 2: Clamp the value to ensure it stays within valid RGB range
        # Even with amplitude fixes, noise can occasionally spike.
        v = int((value + 1) * 127.5)
        
        # Python's max/min ensures we never pass -1 or 256 to rgb()
        v = max(1, min(255, v))

        
        til = {"color": "null", type: "null"}

        if(v < water_threshold):
            # Water
            til = {"color": f"rgb(1,1,{int(v*1.8)})", "type": "ocean", "height": v}
        elif(v < water_threshold + 6):
            til = {"color": "rgb(230,199,115)", "type": "sand", "height": v}
        elif(v > mtn_threshold + 20):
            sn = min(255, int((v - mtn_threshold) * 1.5) + 200)
            til = {"color": f"rgb({sn},{sn},{sn})", "type": "snowPeak", "height": v}
        elif(v > mtn_threshold+random.randint(-5, 5)):
            c = int((v - mtn_threshold+random.randint(55,65)) * 1.5)
            c = max(1, min(255, c))
            if(random.uniform(0, 100) < riverPercentMtn):
                til = {"color": f"rgb(50,80,{random.randint(180, 255)})", "type": "riverBase", "height": v}
            else:
                til = {"color": f"rgb({c},{c},{c})", "type": "rock", "height": v}
        else:
            if(random.uniform(0, 100) < riverPercentGrass):
                til = {"color": f"rgb(50,80,{random.randint(180, 255)})", "type": "riverBase", "height": v}
            else:
                til = {"color": f"rgb(1,{(v - water_threshold)+130 + random.randint(-5, 5)},1)", "type": "grass", "height": v}

        return til
    terrainAttributes = [[noise_to_color(terrain[y][x]) for x in range(tW)] for y in range(tH)]

    for i in range(riverIter):
        bases = 0
        newTerrainAttributes = [[tile.copy() for tile in row] for row in terrainAttributes]
        for y in range(tH):
            for x in range(tW):
                if terrainAttributes[y][x]["type"] == "riverBase":
                    bases += 1
                    directions = []
                    if y > 0:
                        directions.append((y-1, x))
                    if y < tH - 1:
                        directions.append((y+1, x))
                    if x > 0:
                        directions.append((y, x-1))
                    if x < tW - 1:
                        directions.append((y, x+1))
                    for direction in directions:
                        if terrainAttributes[direction[0]][direction[1]]["type"] in ["riverBase", "snowPeak"] or terrainAttributes[direction[0]][direction[1]]["height"] >= terrainAttributes[y][x]["height"]:
                            directions.remove(direction)
                    if len(directions) > 0:
                        
                        #find lowest direction
                        next_tile = directions[0]
                        for direction in directions:
                            
                            if terrainAttributes[direction[0]][direction[1]]["height"] < terrainAttributes[next_tile[0]][next_tile[1]]["height"]:
                                next_tile = direction

                        if(terrainAttributes[next_tile[0]][next_tile[1]]["type"] != "ocean" and terrainAttributes[next_tile[0]][next_tile[1]]["type"] != "river"):
                            newTerrainAttributes[next_tile[0]][next_tile[1]]["color"] = f"rgb(50,80,{random.randint(180, 255)})"
                            newTerrainAttributes[next_tile[0]][next_tile[1]]["type"] = "riverBase"
                        newTerrainAttributes[y][x]["type"] = "river"
                        newTerrainAttributes[y][x]["color"] = f"rgb(50,80,{random.randint(180, 255)})"
                    else:
                        newTerrainAttributes[y][x]["color"] = f"rgb(50,80,{random.randint(180, 255)})"
        terrainAttributes = newTerrainAttributes

    #Render the list
    output = []
    for y in range(0, tH, 2):
        line = Text()
        for x in range(tW):
            top = terrainAttributes[y][x]
            bottom = terrainAttributes[y + 1][x] if y + 1 < tH else 0
            line.append(
                "▄",
                style=f"{bottom['color']} on {top['color']}"
            )

        output.append(line)
    return output

console = Console()
terrain = genTerrain("random")
for line in terrain:
    console.print(line)
