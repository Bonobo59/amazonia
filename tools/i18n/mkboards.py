import sys; sys.path.insert(0,'/home/claude/tr')
from boards import *
from PIL import Image
import os
SRC='/home/claude/game/img/boards/'; OUT='/home/claude/game/img/boards/en/'; os.makedirs(OUT,exist_ok=True)
for f in ['central','central4']:
    im=Image.open(SRC+f+'.webp').convert('RGB')
    replace(im,(1942,492,2185,524),['Gain validation contrat'],['Contract reward'],'lov')
    replace(im,(1942,982,2185,1009),['Cases de forêt minimum'],['Minimum forest zones'],'lov')
    replace(im,(1685,1484,1845,1546),['Emplacement','du jeton presse'],['Press token','location'],'lov')
    replace(im,(1945,1484,2160,1516),['Pioche en fin de tour'],['End-of-turn draw'],'lov')
    replace(im,(2052,718,2165,752),['GARDER 1, DÉFAUSSEZ','LES AUTRES'],['KEEP 1, DISCARD','THE OTHERS'],'caps',align='center')
    im.save(OUT+f+'.webp',quality=88)
print('ok')
# plateaux Exploitant
for c in ['blanc','bleu','orange']:
    im=Image.open(SRC+f'expl_{c}.webp').convert('RGB')
    for box,fr,en in [((36,574,247,636),'Déforester','Deforest'),((334,573,516,634),'Exploiter','Exploit'),((625,574,793,636),'Récolter','Harvest'),
                      ((915,574,1069,636),'Acheter','Buy'),((1173,574,1379,636),'Influencer','Influence')]:
        replace(im,box,[fr],[en],'sc',align='center',maxw=230)
    im.save(OUT+f'expl_{c}.webp',quality=88)
# plateau Forêt
im=Image.open(SRC+'foret.webp').convert('RGB')
for box,fr,en in [((8,484,214,524),'Reboiser','Reforest'),((228,484,434,524),'Protéger','Protect'),((448,484,650,524),'Résister','Resist'),
                  ((664,484,864,524),'Mobiliser','Mobilize'),((878,484,1094,524),'Militer','Campaign')]:
    replace(im,box,[fr],[en],'sc',align='center',maxw=190)
replace(im,(860,792,1062,834),['Fin de tour'],['End of turn'],'sc',align='left',maxw=200)
im.save(OUT+'foret.webp',quality=88)
print('ok2')
