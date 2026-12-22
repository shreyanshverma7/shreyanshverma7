"""Lays the rendered logos out as one transparent picture per theme and width."""
import pathlib,sys
from PIL import Image
IDS="python sql javascript cplusplus c langgraph pytorch tensorflow scikitlearn opencv pandas numpy postgresql mysql react fastapi streamlit aws docker kubernetes terraform git figma illustrator".split()
here=pathlib.Path(__file__).parent; out=pathlib.Path(sys.argv[1])
for theme in ("dark","light"):
    for tail,w,cols,size,rowh in (("",846,8,104,122),("-sm",400,4,96,112)):
        k=2; rows=-(-len(IDS)//cols); im=Image.new("RGBA",(w*k,rows*rowh*k),(0,0,0,0))
        for i,n in enumerate(IDS):
            a=Image.open(here/"out"/theme/f"{n}.png").convert("RGBA").resize((size*k,)*2,Image.LANCZOS)
            cx=(i%cols+.5)*w/cols; cy=(i//cols+.5)*rowh
            im.alpha_composite(a,(round((cx-size/2)*k),round((cy-size/2)*k)))
        f=out/f"tools-{theme}{tail}.webp"; im.save(f,quality=88,method=6); print(f.name,f.stat().st_size//1024,"KB")
