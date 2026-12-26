import sys; from PIL import Image
o,*a=sys.argv[1:]; D='work/look/'; I=[Image.open(D+f+'.jpg') for f in a]; W=max(i.width for i in I); s=Image.new('RGB',(W,sum(i.height for i in I))); y=0
for i in I: s.paste(i,(0,y)); y+=i.height
s.save(D+o+'.jpg',quality=88)
