from itertools import chain
import time
import math
import colorsys
import random
from perlin_noise import PerlinNoise
from countryNameGen import genNames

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

def genTerrain(seed, w, h, countries):
    #process seed
    print('Parsing seed and initializing...')
    if seed == 'random':
        seed = hash(str(time.time_ns()))
    
    seed = abs(int(seed))
    if(seed > 999999999999999):
        seed = seed % 999999999999999
    if(seed == 0):
        seed = 1
    print('Seed generated: '+str(seed))
    #Get base terrain values
    noise = PerlinNoise(octaves=6, seed=seed)
    random.seed(seed)
    tW, tH = w,h
    tScale = 88
    roughZoom = 3
    mtnZoom = 0.5
    mtnPercent = 7
    wtrPercent = 40

    lightForestPercent = 40
    denseForestPercent = 20

    maxCountries = countries
    countryCols = []
    for i in range(maxCountries):
        # Evenly divide the color wheel
        hue = i / maxCountries 
        
        # Keep saturation and value at 1.0 for bright, vibrant colors.
        # (If you want pastel colors, lower saturation to 0.5. If you want darker colors, lower value to 0.7)
        saturation = 1.0
        value = 1.0 
        
        # Convert HSV to RGB (returns floats between 0.0 and 1.0)
        r_float, g_float, b_float = colorsys.hsv_to_rgb(hue, saturation, value)
        
        # Convert to 0-255 integers and format as your specific string
        r = int(r_float * 255)
        g = int(g_float * 255)
        b = int(b_float * 255)
        
        # We use max(1, val) just in case your renderer gets mad at absolute zero
        countryCols.append(f"rgb({max(1, r)},{max(1, g)},{max(1, b)})")


    maxRiverPercent = 5

    riverIter = 30
    windIter = 15
    #1 block = 10km

    print('Generating base noise...')
    rough = [
        [(noise([(i/tScale)*roughZoom, (j/tScale)*roughZoom]) * 0.2) for j in range(tW)] # Multiplied by 0.2
        for i in range(tH)
    ]

    
    mountains = [
        [(noise([(i/tScale)*mtnZoom, (j/tScale)*mtnZoom])*1.1) for j in range(tW)]
        for i in range(tH)
    ]

    terrain = [
        [rough[i][j] + mountains[i][j] for j in range(tW)]
        for i in range(tH)
    ]

    print('Generating water and mountain levels...')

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

        
        til = {'color': 'null', type: 'null'}

        if(v < water_threshold):
            # Water
            til = {'color': f"rgb(1,1,{int(v*1.8)})", 'biome': 'ocean', 'height': v}
        elif(v < water_threshold + 6):
            til = {'color': f"rgb(230,{random.randint(190,210)},115)", 'biome': 'coast', 'height': v}
        elif(v > mtn_threshold + 20):
            sn = min(255, int((v - mtn_threshold) * 1.5) + 200)
            til = {'color': f"rgb({sn},{sn},{sn})", 'biome': 'snowy peaks', 'height': v}
        elif(v > mtn_threshold+random.randint(-5, 5)):

            c = int((v - mtn_threshold+random.randint(55,65)) * 1.5)
            c = max(1, min(255, c))
            til = {'color': f"rgb({c},{c},{c})", 'biome': 'mountain', 'height': v}
        else:

            til = {'color': f"rgb(1,{(v - water_threshold)+130 + random.randint(-5, 5)},1)", 'biome': 'grassTEMP', 'height': v}

        return til
    print('Generating basic biomes...')
    terrainAttributes = [[baseBiomes(terrain[y][x]) for x in range(tW)] for y in range(tH)]

    #Generate wind map
    print('Generating wind map...')
    windDir = [random.choice([-1, 1]), random.choice([-1, 1])]
    windNoised1 = PerlinNoise(octaves=2, seed=seed+1)
    windNoised2 = PerlinNoise(octaves=2, seed=seed+2)
    windMap = [[[windNoised1([(i/tScale)*mtnZoom*1.5, (j/tScale)*mtnZoom*1.5]), windNoised2([(i/tScale)*mtnZoom, (j/tScale)*mtnZoom])] for j in range(tW)] for i in range(tH)]
    windMapWeight = 0.4
    windMap = [[(windMap[y][x][0]*2*windMapWeight + windDir[0]*(1-windMapWeight), windMap[y][x][1]*2*windMapWeight + windDir[1]*(1-windMapWeight)) for x in range(tW)] for y in range(tH)]

    ##DEBUG WINDMAP
    #import numpy as np, matplotlib.pyplot as plt; f=np.array(windMap)[::4,::4]; y,x=np.mgrid[0:f.shape[0],0:f.shape[1]]; plt.quiver(x,y,f[:,:,0],f[:,:,1], angles='xy', scale_units='xy', scale=1); plt.gca().invert_yaxis(); plt.show()
    ##
    terrainAttributes = [[{**terrainAttributes[y][x], 'wetness': 0} for x in range(tW)] for y in range(tH)]
    print('Running precipitation simulation...')
    knownOcean = []
    for y in range(tH):
        for x in range(tW):
            if terrainAttributes[y][x]['biome'] == 'ocean':
                terrainAttributes[y][x]['wetness'] = 1
                if(not knownOcean):
                    knownOcean = [x, y]

    for i in range(windIter):
        print('Wind iteration '+str(i+1)+'/'+str(windIter))
        newTerrainAttributes = [[tile.copy() for tile in row] for row in terrainAttributes]
        for y in range(tH):
            for x in range(tW):
                if not terrainAttributes[y][x]['biome'] == 'ocean':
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
                            if(terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]['biome'] == 'ocean'):
                                avgWetness = 1
                                avgSlope = 0
                                dirLen = 1
                                break
                            else:
                                avgWetness += terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]['wetness']
                                avgSlope += terrainAttributes[upwindTiles[i][1]][upwindTiles[i][0]]['height'] - terrainAttributes[y][x]['height']
                        avgWetness /= dirLen
                        avgSlope /= dirLen
                        #20 is like how much the slopiness affects the wetness. Higher means less effect, lower means more effect.
                        wetnessMult = 1/(1+math.exp(-avgSlope/10))
                        
                        newTerrainAttributes[y][x]['wetness'] = avgWetness * wetnessMult + terrainAttributes[y][x]['wetness'] * (1-wetnessMult)

                    
                    #print(x, y, upwindTiles)
                    #print(wetnessMult)
        terrainAttributes = newTerrainAttributes

   
    minMaxWetness = [0, 0]
    minMaxHeight = [0, 0]
    for y in range(tH):
        for x in range(tW):
            minMaxWetness[0] = min(minMaxWetness[0], terrainAttributes[y][x]['wetness'])
            minMaxWetness[1] = max(minMaxWetness[1], terrainAttributes[y][x]['wetness'])
            minMaxHeight[0] = min(minMaxHeight[0], terrainAttributes[y][x]['height'])
            minMaxHeight[1] = max(minMaxHeight[1], terrainAttributes[y][x]['height'])
    ##DEBUG WETNESSMAP
            # if not terrainAttributes[y][x]['biome'] == 'ocean':
            #     terrainAttributes[y][x]['color'] = lerpRgb(terrainAttributes[y][x]['color'], 'rgb(255,1,255)', terrainAttributes[y][x]['wetness']*50)
    #print(minMaxWetness)
    #print(minMaxHeight)
    #SHOWS WETNESS

    #generate resources &

    
    #rivers
    for y in range(tH):
        for x in range(tW):
            if terrainAttributes[y][x]['biome'] != 'ocean':
                wetPercent = (terrainAttributes[y][x]['wetness']-minMaxWetness[0])/(minMaxWetness[1]-minMaxWetness[0])
                heightPercent = (terrainAttributes[y][x]['height']-minMaxHeight[0])/(minMaxHeight[1]-minMaxHeight[0])
                
                heightReliance = 1.7 #greater than 1

                riverPercent = (((wetPercent/heightReliance + (heightReliance-1)/heightReliance)*(heightPercent))**1.5)*maxRiverPercent
                if(random.uniform(0, 100) < riverPercent and not terrainAttributes[y][x]['biome'] == 'snowy peaks'):
                    terrainAttributes[y][x]['biome'] = 'riverBase'
                    terrainAttributes[y][x]['color'] = f"rgb(1,{random.randint(90, 110)},{random.randint(200, 255)})"

    print('Running river flow simulation...')
    for i in range(riverIter):
        print('River iteration '+str(i+1)+'/'+str(riverIter))
        bases = 0
        newTerrainAttributes = [[tile.copy() for tile in row] for row in terrainAttributes]
        for y in range(tH):
            for x in range(tW):
                if terrainAttributes[y][x]['biome'] == 'riverBase':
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
                        if terrainAttributes[d[0]][d[1]]['biome'] not in ['riverBase', 'snowy peaks'] 
                        and terrainAttributes[d[0]][d[1]]['height'] < terrainAttributes[y][x]['height']
                    ]
                    if len(directions) > 0:
                        
                        #find lowest direction
                        next_tile = directions[0]
                        for direction in directions:
                            
                            if terrainAttributes[direction[0]][direction[1]]['height'] < terrainAttributes[next_tile[0]][next_tile[1]]['height']:
                                next_tile = direction

                        if(terrainAttributes[next_tile[0]][next_tile[1]]['biome'] != 'ocean' and terrainAttributes[next_tile[0]][next_tile[1]]['biome'] != 'freshwater'):
                            #slow propigation in dry places
                            if(random.uniform(0, 1) < terrainAttributes[next_tile[0]][next_tile[1]]['wetness']**0.3 or terrainAttributes[next_tile[0]][next_tile[1]]['wetness'] > 0.5):
                                newTerrainAttributes[next_tile[0]][next_tile[1]]['color'] = f"rgb(50,80,{random.randint(180, 255)})"
                                newTerrainAttributes[next_tile[0]][next_tile[1]]['biome'] = 'riverBase'
                        newTerrainAttributes[y][x]['biome'] = 'freshwater'
                        newTerrainAttributes[y][x]['color'] = f"rgb(1,{random.randint(90, 110)},{random.randint(200, 255)})"
                    else:
                        newTerrainAttributes[y][x]['color'] = f"rgb(1,{random.randint(90, 110)},{random.randint(200, 255)})"
                        newTerrainAttributes[y][x]['biome'] = 'freshwater'
        terrainAttributes = newTerrainAttributes

    #forest biomes
    print('Generating advanced biomes...')
    wet1d = []
    for y in range(tH):
        for x in range(tW):
            if terrainAttributes[y][x]['biome'] == 'grassTEMP':
                wet1d.append(terrainAttributes[y][x]['wetness'])
    wet1d.sort()
    lightForestIndex = int(len(wet1d) * (1 - (lightForestPercent / 100)))
    denseForestIndex = int(len(wet1d) * (1 - ((lightForestPercent + denseForestPercent) / 100)))
    lightForestThreshold = wet1d[lightForestIndex]
    denseForestThreshold = wet1d[denseForestIndex]       
    print(lightForestThreshold, denseForestThreshold)         

    for y in range(tH):
        for x in range(tW):
            if terrainAttributes[y][x]['biome'] == 'grassTEMP':
                if terrainAttributes[y][x]['wetness'] > lightForestThreshold:
                    terrainAttributes[y][x]['biome'] = 'dense forest'
                    terrainAttributes[y][x]['color'] = lerpRgb(terrainAttributes[y][x]['color'], 'rgb(1,1,1)', 50)
                elif terrainAttributes[y][x]['wetness'] > denseForestThreshold:
                    terrainAttributes[y][x]['biome'] = 'light forest'
                    terrainAttributes[y][x]['color'] = lerpRgb(terrainAttributes[y][x]['color'], 'rgb(40,60,1)', 50)
                else:
                    terrainAttributes[y][x]['biome'] = 'plains'

    #genrate resources
    print('Generating resources...')
    orePerlin = PerlinNoise(octaves=6, seed=seed+3)
    oreMap = [[orePerlin([(i/tScale)*mtnZoom*3, (j/tScale)*mtnZoom*3]) for j in range(tW)] for i in range(tH)]
    oreMap = [[(oreMap[y][x]+1)*0.5 for x in range(tW)] for y in range(tH)]
    ##DEBUG OREMAP
    #import numpy as np, matplotlib.pyplot as plt; f=np.array(oreMap)[::1,::1]; plt.imshow(f, cmap='gray', vmin=0, vmax=1); plt.colorbar(); plt.show()
    ##

    print('Running resource distribution simulation...')
    for y in range(tH):
        if y % 10 == 0:
            print('Resource distribution row '+str(y+1)+'/'+str(tH))
        for x in range(tW):
            if 'resource' not in terrainAttributes[y][x]:
                terrainAttributes[y][x]['resource'] = {'type': 'none', 'quantity': 0, 'color': 'rgb(255,255,255)'}
            #stone, then ore (overwrites), then wood (does not overwrite), then plains, then river+clay/gold (overwrites all)
            if(terrainAttributes[y][x]['biome'] == 'mountain'):
                qAvg = 1000
                qRange = 500
                qty = random.randint(qAvg - qRange, qAvg + qRange)


                cAvg = 95
                cRange = 5
                terrainAttributes[y][x]['resource'] = {'type': 'stone', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}
                #20 is the range, 60 is avg
            if(terrainAttributes[y][x]['biome'] == 'snowy peaks'):
                qAvg = 600
                qRange = 300
                qty = random.randint(qAvg - qRange, qAvg + qRange)
                cAvg = 105
                cRange = 10
                terrainAttributes[y][x]['resource'] = {'type': 'stone', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}
            if(terrainAttributes[y][x]['height'] > mtn_threshold - 35):
                #ore may overetite stone
                if(oreMap[y][x] < random.uniform(0.3, 0.5)):
                    qAvg = 500
                    qRange = 250
                    qty = random.randint(qAvg - qRange, qAvg + qRange)

                    cAvg = 200
                    cRange = 20
                    terrainAttributes[y][x]['resource'] = {'type': 'ore', 'quantity': qty, 'color': f"rgb(100,150,{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}
            if(terrainAttributes[y][x]['biome'] == 'dense forest' and terrainAttributes[y][x]['resource']['type'] == 'none'):
                qAvg = 500
                qRange = 150
                qty = random.randint(qAvg - qRange, qAvg + qRange)

                cAvg = 100
                cRange = 10
                terrainAttributes[y][x]['resource'] = {'type': 'wood', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.5)},30)"}
            if(terrainAttributes[y][x]['biome'] == 'light forest' and  terrainAttributes[y][x]['resource']['type'] == 'none'):
                qAvg = 300
                qRange = 100
                qty = random.randint(qAvg - qRange, qAvg + qRange)

                cAvg = 110
                cRange = 10
                terrainAttributes[y][x]['resource'] = {'type': 'wood', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.5)},30)"}
            if(terrainAttributes[y][x]['biome'] == 'freshwater'):
                #generate river
                qty = -1
                terrainAttributes[y][x]['resource'] = {'type': 'freshwater', 'quantity': qty, 'color': lerpRgb(terrainAttributes[y][x]['color'], 'rgb(1,1,255)', 40)}

                #clay and gold
                adj = [(y-1, x), (y+1, x), (y, x-1), (y, x+1), (y-1, x-1), (y-1, x+1), (y+1, x-1), (y+1, x+1)]
                adj = [a for a in adj if a[0] >= 0 and a[0] < tH and a[1] >= 0 and a[1] < tW]
                for a in adj:
                    if terrainAttributes[a[0]][a[1]]['biome'] != 'freshwater' and terrainAttributes[a[0]][a[1]]['biome'] != 'ocean' and random.uniform(0, 1) < 0.7: ##CLAY PERCENT
                        qAvg = 500
                        qRange = 150
                        qty = random.randint(qAvg - qRange, qAvg + qRange)

                        cAvg = 200
                        cRange = 10
                        terrainAttributes[a[0]][a[1]]['resource'] = {'type': 'clay', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},100,100)"}
            if(terrainAttributes[y][x]['biome'] == 'plains' and terrainAttributes[y][x]['resource']['type'] == 'none'):
                qty = -1
                terrainAttributes[y][x]['resource'] = {'type': 'agricultureSoil', 'quantity': qty, 'color': f"rgb(160,80,{random.randint(200, 250)})"} 
            if(terrainAttributes[y][x]['biome'] == 'ocean' or terrainAttributes[y][x]['biome'] == 'coast' and terrainAttributes[y][x]['resource']['type'] == 'none'):
                #generate river
                qty = -1
                terrainAttributes[y][x]['resource'] = {'type': 'salt water', 'quantity': qty, 'color': 'rgb(1,10,80)'}
                if terrainAttributes[y][x]['biome'] == 'coast' and random.uniform(0, 1) < 0.4: ##STONE PERCENT IN COAST
                    qAvg = 1000
                    qRange = 500
                    qty = random.randint(qAvg - qRange, qAvg + qRange)
                    cAvg = 95
                    cRange = 5
                    terrainAttributes[y][x]['resource'] = {'type': 'stone', 'quantity':qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}  
            if(terrainAttributes[y][x]['height'] > mtn_threshold - 20 and terrainAttributes[y][x]['height'] < mtn_threshold + 10 and (terrainAttributes[y][x]['resource']['type'] == 'none' or terrainAttributes[y][x]['resource']['type'] == 'stone' or terrainAttributes[y][x]['resource']['type'] == 'wood')):
                qAvg = 500
                qRange = 250
                qty = random.randint(qAvg - qRange, qAvg + qRange)

                cAvg = 30
                cRange = 10
                terrainAttributes[y][x]['resource'] = {'type': 'coal', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}
    print('Resource distribution row '+str(tH)+'/'+str(tH)+' (complete)')       
            
    #Pass 2 - gold and fill empty with stone
    print('Running secondary resource distribution simulation...')
    for y in range(tH):
        if y % 10 == 0:
            print('Secondary resource distribution row '+str(y+1)+'/'+str(tH))
        for x in range(tW):
            if(terrainAttributes[y][x]['resource']['type'] == 'none'):
                qAvg = 100
                qRange = 50
                qty = random.randint(qAvg - qRange, qAvg + qRange)
                cAvg = 75
                cRange = 5
                terrainAttributes[y][x]['resource'] = {'type': 'stone', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)},{int(((qty-qAvg)/qRange)*cRange+cAvg)})"}
            if terrainAttributes[y][x]['resource']['type'] in ['clay', 'ore']:
                if terrainAttributes[y][x]['resource']['type'] == 'clay':
                    if random.uniform(0, 1) < 0.2: ##GOLD PERCENT IN CLAY
                        qAvg = 50
                        qRange = 20
                        qty = random.randint(qAvg - qRange, qAvg + qRange)
                        cAvg = 250
                        cRange = 5
                        terrainAttributes[y][x]['resource'] = {'type': 'gold', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.84)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.24)})"}
                else:
                    if(random.uniform(0, 1) < 0.1): ##GOLD PERCENT IN ORE
                        qAvg = 50
                        qRange = 20
                        qty = random.randint(qAvg - qRange, qAvg + qRange)
                        cAvg = 250
                        cRange = 5
                        terrainAttributes[y][x]['resource'] = {'type': 'gold', 'quantity': qty, 'color': f"rgb({int(((qty-qAvg)/qRange)*cRange+cAvg)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.84)},{int((((qty-qAvg)/qRange)*cRange+cAvg)*0.24)})"}
    print('Secondary resource distribution row '+str(tH)+'/'+str(tH)+' (complete)')

    #to generate countries, pick n random points on the map with a certain minimum distance apart
    #use a cool voronoi algorithm thingy where the expand out from their points and claim tiles, with different tiles being 'harder' to claim. 
    #every update, plains may take 1 update, dense forest 1, dark 2, mountain 3, snowy peaks 5, river 5, ocean 10, and slope incereases too. 

    #country starting points
    print('Generating countries...')
    minDist = 10
    pointsToExpand = []

    def genPoint(maxIter, name):
        (x,y) = (random.randint(0, tW-1), random.randint(0, tH-1))
        minRelDist = 999999
        for point in pointsToExpand:
            px, py = point['x'], point['y']
            if(math.sqrt((x-px)**2 + (y-py)**2) < minDist):
                minRelDist = math.sqrt((x-px)**2 + (y-py)**2)
        if(terrainAttributes[y][x]['biome'] != 'snowy peaks' and terrainAttributes[y][x]['biome'] != 'ocean' and minRelDist > minDist):
            return {'name': name, 'x': x, 'y': y, 'updateIter': 1}
        elif(maxIter != 0):
            return genPoint(maxIter-1, name)
        else:
            return False
    
    def genCountries():
        pointsToExpand = []
        names = genNames(maxCountries, seed)
        global countryColorMap
        countryColorMap = {
            names[i]: countryCols[i]
            for i in range(len(names))
        }
        for i in range(maxCountries):
            newPoint = genPoint(5, names[i])
            if newPoint:
                pointsToExpand.append(newPoint)
                
        # 1. Change to a Dictionary mapping coordinates to their scheduled occupation turn
        occupied_coords = {}
        
        # Pre-register our starting points into the dictionary and the terrain map
        for p in pointsToExpand:
            occupied_coords[(p['x'], p['y'])] = p['updateIter']
            c_idx = names.index(p['name'])
            terrainAttributes[p['y']][p['x']]['country'] = {
                'name': p['name'], 
                'color': lerpRgb(countryCols[c_idx], terrainAttributes[p['y']][p['x']]['color'], 40)
                
            }
            print(p)
            
        curIter = 0
        cSizes = {name: 1 for name in names}
        
        
        # 2. The loop runs as long as there are points scheduled for the future
        while pointsToExpand:
            if(curIter % 10 == 0):
                print('Country gen iteration ' + str(curIter) + ' (usually finishes at iter 300-500)')
            newPoints = [] 
            pendingPoints = [] 
            
            for point in pointsToExpand:
                if point['updateIter'] == curIter:
                    x, y = point['x'], point['y']
                    
                    # 3. VERIFY OWNERSHIP: Did a faster country steal this tile while we waited?
                    current_owner = terrainAttributes[y][x].get('country', {}).get('name')
                    if current_owner != point['name']:
                        continue # It was stolen! We cannot expand from here.
                    
                    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)]:
                        nx, ny = x + dx, y + dy
                        
                        if 0 <= nx < tW and 0 <= ny < tH:
                            biome = terrainAttributes[ny][nx]['biome']
                            
                            travel_time = None
                            randMod = random.randint(-1, 10)
                            size_penalty = int(cSizes[point['name']]/10) ##size penalty
                            if biome in ['plains', 'coast']: travel_time = 2+randMod
                            elif biome == 'light forest': travel_time = 3+randMod
                            elif biome == 'dense forest': travel_time = 4+randMod
                            elif biome == 'freshwater': travel_time = 22+randMod
                            elif biome == 'mountain': travel_time = 5+randMod
                            elif biome == 'snowy peaks': travel_time = 20+randMod
                            elif biome == 'ocean': travel_time = 30
                            
                            if travel_time is not None:
                                future_iter = curIter + travel_time
                                
                                # 4. Check if unoccupied OR if we can get here FASTER
                                if (nx, ny) not in occupied_coords or future_iter < occupied_coords[(nx, ny)]:
                                    # Claim/Steal the tile and update the fastest time
                                    occupied_coords[(nx, ny)] = future_iter
                                    
                                    c_idx = names.index(point['name'])

                                    terrainAttributes[ny][nx]['country'] = {
                                        'name': point['name'], 
                                        'color': lerpRgb(countryCols[c_idx], terrainAttributes[ny][nx]['color'], 40)
                                        
                                    }
                                        
                                    
                                    newPoints.append({'name': point['name'], 'x': nx, 'y': ny, 'updateIter': future_iter})
                                    cSizes[point['name']] += 1
                                    
                # If the point hasn't activated yet, keep it for the future
                elif point['updateIter'] > curIter:
                    pendingPoints.append(point)
                                
            # Replace the list with ONLY future points + newly generated ones
            pendingPoints.extend(newPoints)
            pointsToExpand = pendingPoints
            
            curIter += 1
        
        for y in range(tH):
            for x in range(tW):
                terrainAttributes[y][x]['border'] = False
                if(terrainAttributes[y][x]['biome'] == 'ocean'):
                    del terrainAttributes[y][x]['country']
                else:
                    for dx, dy in [(0, 1), (1, 0)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < tW and 0 <= ny < tH:
                            if('country' in terrainAttributes[ny][nx] and 'country' in terrainAttributes[y][x] and terrainAttributes[y][x]['country']['name'] != terrainAttributes[ny][nx]['country']['name']):
                                terrainAttributes[y][x]['border'] = True

        print('Expansion finished at iteration:', curIter)    
        return names 
    names = genCountries()
    return terrainAttributes, countryColorMap

if __name__ == '__main__':
    from rich.console import Console
    from rich.text import Text
    import os
    os.environ["COLORTERM"] = "truecolor"    

    startTime = int(time.time() * 1000)
    
    console = Console()
    terrain, names = genTerrain('random', 112, 112, 16)
    tH = len(terrain)
    tW = len(terrain[0])

    ##render
    output = []
    for y in range(0, tH, 2):
        line = Text()
        for x in range(tW):
            top = terrain[y][x]
            bottom = terrain[y + 1][x] if y + 1 < tH else 0
            line.append(
                '▄',
                style=f"{bottom['color']} on {top['color']}"
            )

        output.append(line)
    output.append(Text('\n\n'))
    for y in range(0, tH, 2):
        line = Text()
        for x in range(tW):
            top = terrain[y][x]
            bottom = terrain[y + 1][x] if y + 1 < tH else 0
            line.append(
                '▄',
                style=f"{bottom['resource']['color']} on {top['resource']['color']}"
            )

        output.append(line)
    output.append(Text('\n\n'))
    for y in range(0, tH, 2):
        line = Text()
        for x in range(tW):
            top = terrain[y][x]
            bottom = terrain[y + 1][x] if y + 1 < tH else 0
            if('country' in bottom and 'country' in top):
                line.append(
                    '▄',
                    style=f"{'rgb(1,1,1)' if bottom['border'] else bottom['country']['color']} on {'rgb(1,1,1)' if top['border'] else  top['country']['color']}"
                )
            elif('country' in bottom):
                line.append(
                    '▄',
                    style=f"{'rgb(1,1,1)' if bottom['border'] else bottom['country']['color']} on {'rgb(1,1,60)' if top['biome'] == 'ocean' else 'rgb(100,100,100)'}"
                )
            elif('country' in top):
                line.append(
                    '▄',
                    style=f"{'rgb(1,1,60)' if bottom['biome'] == 'ocean' else 'rgb(100,100,100)'} on {'rgb(1,1,1)' if top['border'] else top['country']['color']}"
                )
            else:
                line.append(
                    '▄',
                    style=f"{'rgb(1,1,60)' if bottom['biome'] == 'ocean' else 'rgb(100,100,100)'} on {'rgb(1,1,60)' if top['biome'] == 'ocean' else 'rgb(100,100,100)'}"
                )

        output.append(line)

    console.clear()
    for line in output:
        console.print(line)
    print('Generation took ' + str(int(time.time() * 1000)-startTime) + ' ms')
    print(str(len(names)), names)