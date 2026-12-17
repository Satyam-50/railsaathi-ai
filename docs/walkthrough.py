"""Build a silent local demo cut from verified production renders."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

folder=Path(__file__).parent
scenes=[
("desktop",0,"Will I make my connection at Howrah?","The demo starts with two trains and a 165-minute gap."),
("desktop",390,"Start with the passenger’s transfer time.","A 25-minute walk and 5-minute buffer leave 135 minutes spare."),
("delay",390,"Now the first train runs 150 minutes late.","Arrival moves to 19:30. Departure is at 19:45. The transfer is 15 minutes short."),
("delay",555,"Which later train could work?","The 20:30 sample service leaves 30 minutes spare. Check seats separately."),
("assistance",410,"Add wheelchair assistance.","The transfer now needs 50 minutes. The 20:30 option still has 10 minutes spare."),
("stale",410,"What happens when updates stop?","After 35 minutes without a report, the verdict changes to uncertain."),
("restored",410,"A fresh update restores the calculation.","The risk is still high. Check the later services and confirm station assistance."),
("restored",585,"Confirm before changing tickets.","All times and services in this walkthrough are simulated.")
]
path=str(folder/"RailSaathi-demo.mp4")
v=cv2.VideoWriter(path,cv2.VideoWriter_fourcc(*"mp4v"),10,(1280,720))
assert v.isOpened()
for i,(name,y,title,line) in enumerate(scenes):
    screen=Image.open(folder/(name+".png")).convert("RGB").crop((80,y,1360,y+568))
    frame=Image.new("RGB",(1280,720),"#0B1739")
    frame.paste(screen)
    draw=ImageDraw.Draw(frame)
    for text,top,size,color,font in [(f"RAILSAATHI AI     /     FOG MODE     •     SIMULATION                                        {i+1:02}   /   08",580,16,"#82C7FF","segoeuib"),(title,608,32,"white","segoeuib"),(line,662,24,"#E0EAFE","segoeui")]:
        draw.text((50,top),text,font=ImageFont.truetype("C:/Windows/Fonts/"+font+".ttf",size),fill=color)
    a=cv2.cvtColor(np.asarray(frame),cv2.COLOR_RGB2BGR)
    for j in range(90):
        a[714:,0:int((i*90+j+1)*1280/720)]=(255,170,68)
        v.write(a)
v.release()
reader=cv2.VideoCapture(path)
assert reader.get(cv2.CAP_PROP_FRAME_COUNT)==720
reader.set(cv2.CAP_PROP_POS_FRAMES,719)
assert reader.read()[0]
reader.release()
