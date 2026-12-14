import asyncio, subprocess, sys, json
from playwright.async_api import async_playwright
N=int(sys.argv[1]); OUT=sys.argv[2]; STILLS=json.loads(sys.argv[3]) if len(sys.argv)>3 else []
W,H=(160,90) if 'DRY' in __import__('os').environ else (1280,720)
html=open('/home/claude/ovos-do-ninho/index.html').read().replace("const Bn={y:0,v:0};","const Bn={y:0,v:0};window.__C=C;window.__get=()=>({K,G,newGame,cycleCam,zombies,P,setCam:v=>{camMode=v;}});")
INIT=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'init.js')).read()
JS=r"""
window.__wp=[];window.__vt=11;window.__fire=false;window.__ph=0;window.__pf=0;window.__done=0;window.__flags={};
window.__place=(pts)=>{const {zombies}=__get();for(const [x,z,sp] of pts){const q=zombies.find(o=>!o.on);if(!q)break;q.g.position.set(x,0,z);
  Object.assign(q,{on:true,state:'run',life:999,vx:0,vz:0,y:0,vy:0,fled:false,ph:Math.random()*6,groanT:.5+Math.random()*3,tw:0,hp:1,sp:sp||3.4,atk:0,deadT:0});
  q.body.rotation.x=0;q.g.scale.setScalar(q.sc);q.g.visible=true;q.puff.visible=false;}};
window.__ring=(cx,cz,n,r,sp)=>{const o=[];for(let i=0;i<n;i++){const a=i/n*6.283+Math.random()*.5,rr=r*(.45+Math.random()*.6);o.push([cx+Math.cos(a)*rr,cz+Math.sin(a)*rr,sp]);}return o;};
window.__clear=()=>{for(const z of __get().zombies){if(z.on&&z.state!=='dead'){z.on=false;z.g.visible=false;z.puff.visible=false;}}};
window.__alive=()=>__get().zombies.filter(z=>z.on&&z.state!=='dead').length;
window.__drive=()=>{const C=__C,{K,G}=__get();G.hp=Math.max(G.hp,90);G.toSpawn=0;if(G.waveBreak>0)G.waveBreak=60;const F=__flags;__pf++;
  if(__ph===0){if(!F.a){F.a=1;__get().setCam(2);__vt=10.5;__wp=[[120,-80],[104,-80],[80,-80]];__place(__ring(120,-122,7,4,3.4));}
    if(!F.b&&C.z>-108){F.b=1;__place(__ring(101,-80,5,3.5,3.8));}
    if(C.x<88&&C.z>-90){__ph=1;__pf=0;__vt=1.4;__fire=true;__wp=[[45,-80]];__clear();__place(__ring(52,-80,9,8,2.6));}}
  else if(__ph===1){if(!F.c&&__pf>110){F.c=1;__place(__ring(50,-78,5,7,2.6));}
    if(__pf>270||(__pf>160&&__alive()===0)){__ph=2;__pf=0;__fire=false;__clear();__vt=10.5;__get().setCam(1);__wp=[[41,-80],[40,-96],[40,-190]];}}
  else if(__ph===2){if(!F.d&&C.z<-88&&C.x<46){F.d=1;__place(__ring(40,-122,7,4,3.6));}
    if(!F.e&&C.z<-118){F.e=1;__place(__ring(40,-152,7,4,3.6));}
    if(C.z<-172){__ph=3;__pf=0;}}
  else{__vt=0;__done++;}
  while(__wp.length>1&&Math.hypot(__wp[0][0]-C.x,__wp[0][1]-C.z)<6)__wp.shift();
  const spd=Math.hypot(C.vx,C.vz);let tv=__vt;
  if(__wp.length&&tv>0){const [tx,tz]=__wp[0];const hd=Math.atan2(tx-C.x,tz-C.z);let e=hd-C.h;while(e>Math.PI)e-=2*Math.PI;while(e<-Math.PI)e+=2*Math.PI;
    const dist=Math.hypot(tx-C.x,tz-C.z);if(__wp.length>1&&dist<16)tv=Math.min(tv,5.5);
    K.KeyA=e>.04;K.KeyD=e<-.04;if(Math.abs(e)>.5)tv=Math.min(tv,5);}else{K.KeyA=K.KeyD=false;}
  K.KeyW=spd<tv-.3;K.KeyS=spd>tv+1.5;K.KeyF=__fire;return __done;};
"""
def ring(cx,cz,n,r,sp=3.4):
    import math,random
    return [[cx+math.cos(i/n*6.283+random.random()*.5)*r*(0.5+random.random()*.6),cz+math.sin(i/n*6.283+random.random()*.5)*r*(0.5+random.random()*.6),sp] for i in range(n)]
EV={}
def at(f,js):EV.setdefault(f,[]).append(js)
import random;random.seed(7)
# phase 1: FP run-overs
at(0,"__get().cycleCam();__vt=10.5;__wp=[[120,-84],[112,-80],[90,-80],[72,-80]];")
at(0,f"__place({json.dumps(ring(120,-128,6,4)+ring(121,-110,3,3))})")
at(150,f"__place({json.dumps(ring(98,-80,5,4,3.8))})")
# phase 2: egg shooting (FP) when x<78
at(330,"__vt=1.6;__fire=true;")
at(330,f"__place({json.dumps(ring(48,-80,8,9,2.6))})")
at(470,f"__place({json.dumps(ring(52,-70,4,6,2.6))})")
# phase 3: high cam run-overs
at(600,"__fire=false;__vt=10.5;__get().setCam(1);__wp=[[44,-80],[40,-86],[40,-120],[40,-175]];")
at(640,f"__place({json.dumps(ring(40,-118,7,4,3.6))})")
at(760,f"__place({json.dumps(ring(40,-150,7,4,3.6))})")
async def main():
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':W,'height':H})
        await pg.add_init_script(INIT)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        async def h(r):
            u=r.request.url
            if 'three.min.js' in u: await r.fulfill(path='/tmp/t3/node_modules/three/build/three.min.js',content_type='application/javascript')
            elif u.endswith('game.html'): await r.fulfill(body=html,content_type='text/html')
            else: await r.abort()
        await pg.route('**/*',h)
        await pg.goto('http://x.test/game.html'); await pg.wait_for_timeout(2500)
        for _ in range(100): await pg.evaluate("window.__step(33.333)")
        await pg.evaluate("window.__get().newGame('zumbi')")
        await pg.evaluate(JS)
        await pg.evaluate("const G=__get().G;G.wave=6;G.waveBreak=0;G.toSpawn=0;Object.assign(__C,{x:120,z:-150,h:0,vx:0,vz:0});__vt=0;")
        for _ in range(15): await pg.evaluate("__step(33.333)")
        await pg.evaluate("__ph=0;__flags={};__pf=0;__done=0;__fire=false;")
        i=0
        while i<N:
            done=await pg.evaluate("const d=__drive();__step(33.333);d")
            if done>40: break
            jpg=await pg.screenshot(type='jpeg',quality=92)
            ff.stdin.write(jpg)
            i+=1
            if i%90==0:
                open(f'/home/claude/video/s3_{i}.jpg','wb').write(jpg)
                print(i,await pg.evaluate("[__ph,Math.round(__C.x),Math.round(__C.z),__get().G.kills,__alive()]"),flush=True)
        print(errs or 'ok', await pg.evaluate("[__C.x,__C.z,__get().G.kills]"))
        await b.close()
    ff.stdin.close(); ff.wait()
asyncio.run(main())
