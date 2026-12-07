
import sys,glob
from PIL import Image
d,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
I=[Image.open(f).convert('RGB') for f in sorted(glob.glob(d+'/m*.png'))]
I=[i.crop((int(sys.argv[4]) if len(sys.argv)>4 else 0,0,i.width,i.height)) for i in I]
I=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in I]; h=I[0].height
o=Image.new('RGB',(cols*(w+6),((len(I)+cols-1)//cols)*(h+6)),'red')
for k,i in enumerate(I): o.paste(i,((k%cols)*(w+6),(k//cols)*(h+6)))
o.save(d+'/grid.png')
