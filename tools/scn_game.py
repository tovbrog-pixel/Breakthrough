"""Play one scenario game headless and write the result as JSON.
usage: python tools/scn_game.py SCENARIO SEED MODE OUT.json [CHROME]
MODE: static = the player's units hold where they stand or arrive and attack when the odds allow
         ai     = the game's own computer player moves the player's side
         drop   = static, with the airborne divisions set down beside German units deep inland (tests cut-off airborne)
         push   = a simple attacker: each unit marches on the nearest enemy-held scorecard town, artillery follows, and units attack when the odds allow"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
SCNID = sys.argv[1]; SEED = int(sys.argv[2]); US = sys.argv[3]; OUT = sys.argv[4]
CHROME = sys.argv[5] if len(sys.argv) > 5 else '/usr/bin/google-chrome'
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = 'file://' + os.path.join(root, 'build', 'demo.html')
INIT = """(()=>{let a=%d>>>0;Math.random=function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})()""" % SEED

PUSH = """()=>{const U=__d.units,S=__d.SCN,G=__d.GAMEX,M=__d.map,d=__d.dist;
 const objs=new Set([...(S.hist||[]).filter(b=>b.town).map(b=>b.town),...(S.need||[])]);
 const pick=f=>M.setts.filter(s=>G.ctrl[s.center]!==1&&f(s)).map(s=>s.center);
 const obj=pick(s=>objs.has(s.name)),any=pick(()=>true),foes=U.filter(u=>u.side==='R').map(u=>u.hex),load=new Map();
 const mine=U.filter(u=>u.side==='B'&&u.type!=='art');
 for(const u of mine){const cand=obj.length?obj:any.length?any:foes;let best=-1,bs=1e9;
  for(const h of cand){const sc=d(u.hex,h)+(load.get(h)||0)*2;if(sc<bs){bs=sc;best=h}}
  if(best<0)continue;load.set(best,(load.get(best)||0)+1);u.ord=best===u.hex?null:{wps:[best]}}
 for(const u of U.filter(u=>u.side==='B'&&u.type==='art')){const f=mine.slice().sort((a,b)=>d(a.hex,u.hex)-d(b.hex,u.hex))[0];u.ord=f&&d(f.hex,u.hex)>1?{wps:[f.hex]}:null}}"""

async def settle(pg):
    for _ in range(3000):
        await pg.wait_for_timeout(20)
        if await pg.evaluate("()=>!!__d.anim"):
            await pg.evaluate("()=>document.getElementById('skip').click()")
        else:
            return

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 900})
        await pg.add_init_script(INIT)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(PAGE); await pg.wait_for_timeout(2000)
        await pg.evaluate("()=>__d.loadScenario('" + SCNID + "')"); await pg.wait_for_timeout(800)
        abn0 = await pg.evaluate("()=>__d.units.filter(u=>u.abn).map(u=>({id:u.id,lab:u.lab,name:u.name}))")
        if US == 'drop':
            await pg.evaluate('''()=>{const U=__d.units,HX=__d.HX,occ=new Set(U.map(u=>u.hex)),near={'82':'30Bde','101':'243','6AB':'21Pz'};
              for(const u of U.filter(v=>v.abn)){const g=U.find(v=>v.lab===near[u.lab]);if(!g)continue;const h=HX[g.hex].nb.find(n=>!occ.has(n)&&__d.map.terr[n]!=='lake');if(h===undefined)continue;u.hex=u.moveStart=u.start=h;occ.add(h)}}''')
        tl = []
        for _ in range(60):
            if await pg.evaluate("()=>!!__d.GAMEX.over"): break
            if US == 'ai': await pg.evaluate("()=>__d.aiPlot('B')")
            if US == 'push': await pg.evaluate(PUSH)
            await pg.evaluate("()=>__d.execute()"); await settle(pg)
            if await pg.evaluate("()=>__d.GAMEX.phase") == 'combat':
                await pg.evaluate("()=>__d.aiAttacks('B')"); await pg.evaluate("()=>__d.resolve()"); await settle(pg)
            if await pg.evaluate("()=>__d.GAMEX.phase") == 'bt':
                await pg.evaluate("()=>__d.bt()"); await settle(pg)
            tl.append(await pg.evaluate('''()=>{const G=__d.GAMEX,U=__d.units,M=__d.map,hb=(__d.ISL.hb||{});
              return {turn:G.turn-1,date:document.getElementById('gTurn').textContent.split('· ')[1],us:U.filter(u=>u.side==='B').length,
                de:U.filter(u=>u.side==='R').length,meuse:hb.minD,german:M.setts.filter(s=>G.ctrl[s.center]===2&&s.name!=='Prüm').map(s=>s.name)}}'''))
        res = await pg.evaluate("()=>({over:__d.GAMEX.over,card:__d.histCard(true),hb:__d.ISL.hb,thrusts:(__d.ISL.assaults||[]).map(a=>a.id+': '+a.approaches.join(' + '))})")
        res['airborne'] = await pg.evaluate('''a=>{const G=__d.GAMEX,U=__d.units;return a.map(x=>{const L=G.log.filter(e=>e.why==='sup'&&e.side==='B'&&e.txt.includes(x.name)),n=c=>L.filter(e=>c.test(e.code)).length,cut=L.find(e=>/^(CA|DR|C[0-9])$/.test(e.code)),u=U.find(v=>v.side==='B'&&v.id===x.id);
          return {lab:x.lab,name:x.name,carried:n(/^CA$/),drops:n(/^DR$/),count:n(/^C[0-9]$/),firstCut:cut?cut.turn:null,fate:u?(u.red?'alive, reduced':'alive'):(n(/^SR$/)?'surrendered':'destroyed in battle')}})}''', abn0)
        res.update(scenario=SCNID, seed=SEED, us=US, timeline=tl, errors=errs)
        os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
        open(OUT, 'w').write(json.dumps(res, indent=1))
        c = res['card']; o = res['over'] or {}
        print(SCNID, SEED, US, o.get('level'), '| ahead', sum(x['r'] == 1 for x in c), 'behind', sum(x['r'] == -1 for x in c),
              ('| closest to Meuse %s hexes ' % (res['hb'] or {}).get('minD') if SCNID == 'bulge' else '') + '| errors', len(errs))
        await b.close()
        if errs: sys.exit(1)
asyncio.run(main())
