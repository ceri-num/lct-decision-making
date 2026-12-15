from hackagames.py421 import GameMaster
from py421bot import FirstBot, QBot

# Instanciate Game-Master (handling the game and the players) and a bot player
gameMaster= GameMaster("Solo")
bot= QBot()

# Start 1000 games with your bot:
results= gameMaster.launchLocal( [bot], 50000 )

# And analyze the result:
botResults= results[0]
print( f"Average score: {sum(botResults)/len(botResults)}" )
average5000= sum( botResults[-5000:]) / 5000
print( f"Average last 5k: {average5000}" )

# Plot: 
import matplotlib.pyplot as plt

scores= []
size= len(botResults)
for i in range(0, size, 500) :
    s= min(i+500, size)
    scores.append( sum([ x for x in botResults[i:s] ]) / (s-i) )
plt.plot( [ 500*i for i in range(len(scores)) ], scores )
plt.plot( [0, len(botResults)-1], [average5000, average5000] )
plt.show()