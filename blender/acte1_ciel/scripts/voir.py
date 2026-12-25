import sys; from PIL import Image; import numpy as np
a=np.asarray(Image.open(sys.argv[1])).astype(float); al=a[...,3:]/255; Image.fromarray(np.uint8(np.clip(a[...,:3]*al+110*(1-al),0,255))).save(sys.argv[2])
