"""Traces the colour maps from maps.js into clean outlines, shapes.json. Needs numpy, scipy, scikit-image and pillow."""
import json,pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import find_contours,approximate_polygon
here=pathlib.Path(__file__).parent; out={}
for f in sorted((here/"maps").glob("*.png")):
    im=np.asarray(Image.open(f).convert("RGB")).astype(float); r,g=im[...,0],im[...,1]; H,W=r.shape; big=max(H,W)-8
    tone=np.where(np.maximum(r,g)<60,0,np.where(g>r,2,np.where(r>170,1,3))); o=dict(w=round((W-8)/big,4),h=round((H-8)/big,4))
    for k,n in ((1,"ink"),(3,"soft"),(2,"amber")):
        m=nd.gaussian_filter(np.pad(nd.median_filter(tone==k,5).astype(float),2),1.6); d=""
        for c in find_contours(m,.5):
            c=approximate_polygon(c,.7)
            if len(c)<4 or np.ptp(c,0).max()<14: continue
            d+="M"+"L".join(f"{(x-2-W/2)/big*1000:.0f} {(y-2-H/2)/big*1000:.0f}" for y,x in c[:-1])+"Z"
        if d:o[n]=d
    out[f.stem]=o
(here/"shapes.json").write_text(json.dumps(out)); print(len(out),sum(len(json.dumps(v)) for v in out.values())//1024,"KB")
