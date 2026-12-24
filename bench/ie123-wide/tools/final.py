# captures for the player: original (both screens) next to the proposal (world 16:9 above, map 4:3 below), same moment
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
def one(o,w,out,title):
    a=Image.open(f'out/wide/{o}_both.png'); top=a.crop((0,0,400,240)); bot=a.crop((40,240,360,480)); wide=Image.open(f'out/wide/{w}.png')
    W=Image.new('RGB',(1640,960),(24,24,24)); d=ImageDraw.Draw(W); y=50
    W.paste(top.resize((667,400),3),(20,y)); W.paste(bot.resize((533,400),3),(87,y+420))
    W.paste(wide.resize((853,480),3),(740,y)); W.paste(top.crop((40,0,360,240)).resize((507,380),3),(913,y+495))
    d.text((20,12),'Original',font=F,fill='white'); d.text((740,12),title,font=F,fill='white'); W.save(f'out/wide/final/{out}.png')
import os; os.makedirs('out/wide/final',exist_ok=True)
P='Prueba: mundo en 16:9 arriba, mapa abajo (montaje de las dos pantallas)'
one('k1o_60','k1w_60','ie1_andando',P); one('k2o_8','k2w_8','ie2_quieto',P)
def pair(rows,out):
    W=Image.new('RGB',(1520,len(rows)*490+40),(24,24,24)); d=ImageDraw.Draw(W); d.text((10,8),'Original',font=F,fill='white'); d.text((660,8),'16:9',font=F,fill='white')
    for i,(o,w) in enumerate(rows):
        W.paste(Image.open(f'out/wide/{o}.png').resize((640,480),3),(5,40+i*490)); W.paste(Image.open(f'out/wide/{w}.png').resize((853,480),3),(660,40+i*490))
    W.save(f'out/wide/final/{out}.png')
pair([('k6o_102','k6w_102'),('k4o_170','k4w_170'),('k3o_12','k3w_12')],'bordes_interior_dialogo')
