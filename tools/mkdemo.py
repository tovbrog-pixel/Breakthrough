"""Build build/demo.html: the game plus a test hook (window.__d) that a headless browser can drive."""
import os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
a = "const GAME={turn:1,"
i = t.index(a); j = t.index("\n", i)
hook = ("\nwindow.__d={histCard:f=>histCard(f),get ISL(){return GAME.isl},aiPlot:s=>aiPlot(s),loadScenario:(i,o)=>loadScenario(i,o),"
        "get GAMEX(){return GAME},get map(){return MAP},get units(){return UNITS},get HX(){return HX},"
        "execute:()=>execute(),get anim(){return ANIM},hexId:h=>hexId(h),aiAttacks:s=>aiAttacks(s),"
        "resolve:()=>resolveCombat(),bt:()=>runBreakthrough(),stretched:u=>stretched(u),get SCN(){return SCN},dist:(a,b)=>dist(a,b)};")
t = t[:j] + hook + t[j:]
os.makedirs(os.path.join(root, 'build'), exist_ok=True)
open(os.path.join(root, 'build', 'demo.html'), 'w', encoding='utf-8').write(t)
print('build/demo.html written')
