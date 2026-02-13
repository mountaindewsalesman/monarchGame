from rich.console import Console
from rich.text import Text
from itertools import chain
import time
import math
import random
from perlin_noise import PerlinNoise

def lerpRgb(color1, color2, percent):
    # Convert percent (0–100) to 0–1
    t = percent / 100.0

    # Helper to parse string format if needed
    def parse(color):
        if isinstance(color, str):
            nums = color[4:-1].split(',')
            return tuple(map(int, nums))
        return color

    r1, g1, b1 = parse(color1)
    r2, g2, b2 = parse(color2)

    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)

    return f"rgb({r},{g},{b})"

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
    mtnZoom = 0.5
    mtnPercent = 7
    wtrPercent = 40
    riverPercentMtn = 3
    riverPercentGrass = 0.3
    riverIter = 30
    windIter = 30
    #1 block = 10km


    rough = [
        [(noise([(i/tW)*roughZoom, (j/tH)*roughZoom]) * 0.2) for j in range(tW)] # Multiplied by 0.2
        for i in range(tH)
    ]

    
    mountains = [
        [(noise([(i/tW)*mtnZoom, (j/tH)*mtnZoom])*1.1) for j in range(tW)]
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
    def baseBiomes(value):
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
            til = {"color": f"rgb(230,{random.randint(190,210)},115)", "type": "sand", "height": v}
        elif(v > mtn_threshold + 20):
            sn = min(255, int((v - mtn_threshold) * 1.5) + 200)
            til = {"color": f"rgb({sn},{sn},{sn})", "type": "snowPeak", "height": v}
        elif(v > mtn_threshold+random.randint(-5, 5)):
            #if(random.uniform(0, 100) < riverPercentMtn):
            #    til = {"color": f"rgb(30,80,{random.randint(180, 255)})", "type": "riverBase", "height": v}
            #else:
            c = int((v - mtn_threshold+random.randint(55,65)) * 1.5)
            c = max(1, min(255, c))
            til = {"color": f"rgb({c},{c},{c})", "type": "rock", "height": v}
        else:
            #if(random.uniform(0, 100) < riverPercentGrass):
            #    til = {"color": f"rgb(30,80,{random.randint(180, 255)})", "type": "riverBase", "height": v}
            #else:
            til = {"color": f"rgb(1,{(v - water_threshold)+130 + random.randint(-5, 5)},1)", "type": "grass", "height": v}

        return til
    terrainAttributes = [[baseBiomes(terrain[y][x]) for x in range(tW)] for y in range(tH)]

    #Generate wind map
    windDir = [random.choice([-1, 1]), random.choice([-1, 1])]
    windNoised1 = PerlinNoise(octaves=2, seed=seed+1)
    windNoised2 = PerlinNoise(octaves=2, seed=seed+2)
    windMap = [[[windNoised1([(i/tW)*mtnZoom*1.5, (j/tH)*mtnZoom*1.5]), windNoised2([(i/tW)*mtnZoom, (j/tH)*mtnZoom])] for j in range(tW)] for i in range(tH)]
    windMapWeight = 0.4
    windMap = [[(windMap[y][x][0]*2*windMapWeight + windDir[0]*(1-windMapWeight), windMap[y][x][1]*2*windMapWeight + windDir[1]*(1-windMapWeight)) for x in range(tW)] for y in range(tH)]

    ##DEBUG WINDMAP
    #import numpy as np, matplotlib.pyplot as plt; f=np.array(windMap)[::4,::4]; y,x=np.mgrid[0:f.shape[0],0:f.shape[1]]; plt.quiver(x,y,f[:,:,0],f[:,:,1], angles='xy', scale_units='xy', scale=1); plt.gca().invert_yaxis(); plt.show()
    ##
    terrainAttributes = [[{**terrainAttributes[y][x], "wetness": 0} for x in range(tW)] for y in range(tH)]

    knownOcean = []
    for y in range(tH):
        for x in range(tW):
            if terrainAttributes[y][x]["type"] == "ocean":
                terrainAttributes[y][x]["wetness"] = 1
                if(not knownOcean):
                    knownOcean = [x, y]

    for i in range(windIter):
        newTerrainAttributes = [[tile.copy() for tile in row] for row in terrainAttributes]
        for y in range(tH):
            for x in range(tW):
                if not terrainAttributes[y][x]["type"] == "ocean":
                    upwindTiles = [[x-windMap[y][x][0], y-windMap[y][x][1]], [x-windMap[y][x][0]*2, y-windMap[y][x][1]*2], [x-windMap[y][x][0]*3, y-windMap[y][x][1]*3]]
                    
                    upwindTiles = [
                        [int(round(d[0]+random.uniform(-1, 1))), int(round(d[1]+random.uniform(-1, 1)))] for d in upwindTiles
                    ]
                    upwindTiles = [
                        # Remove duplicates of the current tile
                        d for d in upwindTiles
                        if not d[0] == x and not d[1] == y
                    ]
                    #tiles outside map are considered ocean
                    for i in range(len(upwindTiles)):
                        if upwindTiles[i][0] < 0 or upwindTiles[i][0] >= tW or upwindTiles[i][1] < 0 or upwindTiles[i][1] >= tH:
                            upwindTiles[i] = knownOcean

                    dirLen = len(upwindTiles)
                    wetnessMult = 0
                    if dirLen != 0:
                        avgWetness = 0
                        avgSlope = 0
                        for i in range (dirLen):
                            if(terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]["type"] == "ocean"):
                                avgWetness = 1
                                avgSlope = 0
                                dirLen = 1
                                break
                            else:
                                avgWetness += terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]["wetness"]
                                avgSlope += terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]["height"] - terrainAttributes[y][x]["height"]
                        avgWetness /= dirLen
                        avgSlope /= dirLen
                        #20 is like how much the slopiness affects the wetness. Higher means less effect, lower means more effect.
                        wetnessMult = 1/(1+math.exp(-avgSlope/3))
                        
                        newTerrainAttributes[y][x]["wetness"] = avgWetness * wetnessMult + terrainAttributes[y][x]["wetness"] * (1-wetnessMult)

                    
                    #print(x, y, upwindTiles)
                    #print(wetnessMult)
        terrainAttributes = newTerrainAttributes

    for y in range(tH):
        for x in range(tW):
            terrainAttributes[y][x]["color"] = lerpRgb(terrainAttributes[y][x]["color"], "rgb(255,1,255)", terrainAttributes[y][x]["wetness"]*50)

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
                    directions = [ 
                        d for d in directions 
                        if terrainAttributes[d[0]][d[1]]["type"] not in ["riverBase", "snowPeak"] 
                        and terrainAttributes[d[0]][d[1]]["height"] < terrainAttributes[y][x]["height"]
                    ]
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
                        newTerrainAttributes[y][x]["color"] = f"rgb(30,80,{random.randint(180, 255)})"
                    else:
                        newTerrainAttributes[y][x]["color"] = f"rgb(30,80,{random.randint(180, 255)})"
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
#782879977003
#619797084012
for line in terrain:
    console.print(line)
