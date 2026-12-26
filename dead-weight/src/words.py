import json
CY='43ffff';PU='7a00e0';W=[]
def w(t,i,o,x,y,h,col='ffffff',**k): W.append(dict(t=t,x=x,y=y,h=h,col=col,**{'in':i,'out':o},**k))
Y='ffe600';P='ff2f8e';WH='ffffff'
w('I',8.50,9.33,.13,.30,.30,WH,rot=-6); w('DRAGGED',8.72,9.33,.42,.78,.26,Y,rot=-4,track=0)
w('MY',9.35,10.83,.27,.50,.24,WH,on=[PU,'5c00b0','9010ff'],tol=45); w('HEART',9.50,10.15,.50,.82,.34,P,on=[PU,'5c00b0','9010ff'],tol=45,rot=-3)
w('THROUGH',10.12,10.83,.5,.80,.22,Y,on=[PU,'5c00b0','9010ff'],tol=45); w('FIRE!',10.85,11.83,.5,.45,.56,'ff7a00',rot=-5)
w('AND',11.86,12.52,.58,.20,.16,WH,rot=-4); w('RAIN',11.86,12.52,.855,.40,.22,P,on=[CY],tol=38)
w('I WORE',12.56,13.33,.765,.38,.235,Y,on=[CY],tol=38,rot=3)
w('MY',13.35,14.83,.13,.22,.20,WH,rot=-5,track=0); w('LOVE',13.55,14.83,.74,.34,.42,P,rot=-4,track=0)
w('JUST',14.02,14.83,.20,.80,.22,WH,rot=-3,track=0); w('LIKE A',14.86,15.72,.5,.17,.24,WH,rot=-3,track=0); w('CHAIN',15.72,16.33,.5,.80,.32,Y,rot=-4,track=0)
w('CHAIN',16.35,17.33,.5,.76,.25,Y,rot=-4)
OR=['ff8a2a','ff6a2a','ffb020','ffd820','fff050']
w('LET',27.22,27.92,.17,.24,.30,WH,on=OR,tol=40,rot=-5); w('IT',27.66,27.92,.84,.24,.30,WH,on=OR,tol=40,rot=5)
BL=['0a3a6a','0a2850','104a7a','061a38']
w('GO',28.38,28.92,.78,.19,.30,Y,on=BL,tol=30,rot=-3)
LI=['fff060','ffe020','60f0d0','c0f070','e8f060','a0f0a0']
w('CLOSE',29.98,31.05,.155,.24,.17,WH,rot=-4,track=0); w('YOUR HEART',30.25,31.05,.185,.42,.115,P,rot=-4,track=0)
w('OPEN',31.10,32.42,.79,.24,.20,WH,rot=4,track=0); w('YOUR MIND',31.45,32.42,.80,.46,.14,'14e0ff',rot=4,track=0)
w('LEAVE THE',33.60,34.10,.5,.24,.24,WH,rot=-3); w('WEIGHT',34.05,34.42,.5,.62,.44,Y,rot=-3)
w('OF THE YEAR',34.62,35.92,.40,.86,.19,WH,rot=-3,track=0)
w('BEHIND',36.00,36.92,.36,.80,.32,Y,rot=-4)
w('RI',40.42,41.92,.17,.46,.52,Y,rot=-5,track=0); w('SE!',40.42,41.92,.80,.46,.52,Y,rot=5,track=0)
w('ON',43.05,43.42,.78,.24,.30,WH,rot=-4); w('THE',43.44,43.92,.22,.30,.28,WH,rot=-4); w('CHAIN',43.94,44.42,.66,.26,.36,Y,rot=-4)
w('THAT',44.44,44.67,.28,.22,.24,'14c8ff',rot=-4); w('HELD',44.67,44.92,.32,.80,.32,P,rot=-3); w('ME',44.94,45.42,.5,.80,.42,WH,rot=-3)
w('DOWN',45.70,46.42,.5,.80,.40,P,rot=-4)
GO=['ffd800','ffe020','f0b800','ffcc00','fff040']
w('RISE',47.88,48.92,.5,.42,.80,WH,on=GO,tol=30,w=.92,close=9)
json.dump(W,open('src/words.json','w'),indent=0)
