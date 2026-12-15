from hacka import DataTree
import random

class FirstBot :
    # Player interface :
    def wakeUp(self, playerId, numberOfPlayers, gameConf):
        pass

    def perceive(self, gameState):
        self._horizon= gameState.child(1).digit(1)
        self._dices= gameState.child(2).digits()
        self._score= gameState.child(2).value(1)
        print( f"{self._dices} : {self._score}" )

    def decide(self):
        return DataTree('keep-keep-keep')

    def sleep(self, result):
        pass

class QBot :
    def __init__(self):
        self._epsilon= 0.1
        self._alpha= 0.1 # learning rate, speed that an incoming experience erases the oldest.
        self._qvalues= { "wakeUp": {"roll-roll-roll": 0.0} }

    def bestaction( self, state ) :
        allActions= list(self._qvalues[state].keys())
        bestaction= allActions[0]
        bestvalue= self._qvalues[state][bestaction]
        for a in allActions :
            if bestvalue < self._qvalues[state][a] : 
                bestaction= a
                bestvalue= self._qvalues[state][a]
        return bestaction

    def updateQvalues(self, previous_state, action, current_state, reward):
        if current_state not in self._qvalues.keys() :
            self._qvalues[current_state]= {
                "keep-keep-keep":0.0, "roll-keep-keep":0.0, "keep-roll-keep":0.0,
                "roll-roll-keep":0.0, "keep-keep-roll":0.0, "roll-keep-roll":0.0,
                "keep-roll-roll":0.0, "roll-roll-roll":0.0 }
        
        value= max(self._qvalues[current_state].values())
        experience= reward + value
        self._qvalues[previous_state][action] = self._alpha * experience + (1-self._alpha) * self._qvalues[previous_state][action]

    # Player interface :
    def wakeUp(self, playerId, numberOfPlayers, gameConf):
        self._state= "wakeUp"
        self._action= "roll-roll-roll"
        self._score= 0

    def encodeState(self, h, dices):
        return f"{h}|{dices[0]}-{dices[1]}-{dices[2]}"
    
    def perceive(self, gameState):
        self._horizon= gameState.child(1).digit(1)
        self._dices= gameState.child(2).digits()
        newScore= gameState.child(2).value(1)
        # Learn:
        newState= self.encodeState(self._horizon, self._dices)
        self.updateQvalues(
            self._state, self._action,
            newState, newScore-self._score
        )
        # Switch:
        self._state= newState
        self._score= newScore
    
    def decide(self):
        allAction = [ 'keep-keep-keep', 'keep-keep-roll', 'keep-roll-keep', 'keep-roll-roll',
            'roll-keep-keep', 'roll-keep-roll', 'roll-roll-keep', 'roll-roll-roll' ]
        if random.random() < self._epsilon :
            self._action= random.choice( allAction )
        else :
            self._action= self.bestaction( self._state ) 
        return DataTree(self._action)

    def sleep(self, result):
        pass


class DTBot(QBot):
    def encodeState(self, h, dices):
        if h == 0 :
            return 'end'
        if dices[2] == 1 :
            if dices[1] == 2 :
                    if dices[0] == 4 :
                        return "4-2-1"
                    return "X-2-1"
            if dices[1] == 1 :
                    return "X-1-1"
            return "X-X-1"
        return "X-X-X"