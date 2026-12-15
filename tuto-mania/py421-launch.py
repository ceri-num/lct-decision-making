from hackagames.py421 import GameMaster
from py421bot import FirstBot, QBot, DTBot

# Instanciate Game-Master (handling the game and the players) and a bot player
gameMaster= GameMaster("Solo")
bot= DTBot()
botName= str(bot.__class__)

# Start 1000 games with your bot:
results= gameMaster.launchLocal( [bot], 50000 )

# And analyze the result:
botResults= results[0]
print( f"Average score: {sum(botResults)/len(botResults)}" )
average5000= sum( botResults[-1000:]) / 1000
print( f"Average last 5k: {average5000}" )

# Load json
import matplotlib.pyplot as plt, os, json

# Si le fichier n'existe pas, on le crée avec la valeur par défaut
if not os.path.exists("./py421-results.json"):
    with open("./py421-results.json", "w", encoding="utf-8") as f:
        json.dump({"160": [160 for i in range(5000) ]}, f, indent=4)

# Sinon, on le lit
with open("./py421-results.json", "r", encoding="utf-8") as f:
    allresults= json.load(f)

allresults[botName]= botResults
with open("./py421-results.json", "w", encoding="utf-8") as f:
    json.dump(allresults, f, indent=4)

# Plot:
for rname in allresults :
    r= allresults[rname]
    scores= []
    size= len(r)
    for i in range(0, size, 500) :
        s= min(i+500, size)
        scores.append( sum([ x for x in r[i:s] ]) / (s-i) )
    plt.plot( [ 500*i for i in range(len(scores)) ], scores )
plt.plot( [0, len(r)-1], [average5000, average5000] )
plt.show()