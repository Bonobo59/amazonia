import sys, os
from engine import *
from tr_en import T
from PIL import Image
DECKS={'at':'4f2f39e3-Cartes_exploitants.pdf','pr':'2f99b531-Cartes_protecteurs.pdf','ct':'0db31fcc-Cartes_contrats.pdf',
 'en':'247c07d9-Cartes_enqu_tes.pdf','ev':'80410f82-Cartes__v_nements.pdf','ob':'3f853ae7-Cartes_objectifs.pdf',
 'obb':'b9a947a5-Cartes_objectifs_back.pdf','lx':'c1652180-Cartes_bien_de_luxe.pdf'}
SZ={'at':(422,589),'pr':(422,589),'en':(422,589),'ev':(589,422),'ct':(295,448),'ob':(736,469),'obb':(736,469),'lx':(589,422)}
OUT='/home/claude/game/img/cards/en/'; os.makedirs(OUT,exist_ok=True)
def cc(im,w,h):
    W,H=im.size; x=(W-w)//2; y=(H-h)//2; return im.crop((x,y,x+w,y+h))
codes=sys.argv[1:]
if __name__!="__main__": codes=[]
for code in codes:
    k=code.rstrip('0123456789'); p=int(code[len(k):])-1
    import engine; engine.CLIP=SZ[k]; engine.FORCE_LEFT=(k=='lx')
    try: img,bl=process(DECKS[k],p,T[code])
    except Exception as ex: print("ERR",code,ex); continue
    if len(bl)!=len(T[code]): print('!! nb blocs',code,len(bl),len(T[code]))
    c=cc(img,*SZ[k]); c.save(OUT+code+'.webp',quality=90)
    if k=='obb':
        c.crop((0,0,364,469)).rotate(180).save(OUT+'obbF'+code[3:]+'.webp',quality=90)
        c.crop((736-364,0,736,469)).save(OUT+'obbE'+code[3:]+'.webp',quality=90)
print('ok',len(codes))
