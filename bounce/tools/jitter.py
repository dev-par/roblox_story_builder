"""Find stutter before drawing: jumps in speed (camera, bodies, limbs) inside a shot. python bounce/tools/jitter.py bounce/clips/<name>
Under about 0.7 on a leg is a normal footstep. Look at cam.* hits outside a cut or a shake, and at anything above 1."""
import os,sys;sys.path.insert(0,os.path.abspath(sys.argv[1]))
import story
for b in range(len(story.SEGMENTS)):
    fr=story.build(b).bake(60)["frames"]
    tr={}
    for i,f in enumerate(fr):
        c=f["cam"];k=f.get("cut",0)
        for n,v in (("cam.pos",c["pos"]),("cam.target",c["target"]),("cam.lens",[c["sx"]*40,c["sy"]*40,c["fov"]/4,c["roll"]/4])):
            tr.setdefault((n,k),[]).append((i,v))
        for a,s in f["actors"].items():
            if s["vis"]:
                tr.setdefault((a+".loc",0),[]).append((i,s["loc"])); tr.setdefault((a+".torso",0),[]).append((i,[x*2 for x in s["joints"]["Torso"]]+[s["yaw"]*2])); tr.setdefault((a+".head",0),[]).append((i,[x*2 for x in s["joints"]["Head"]]))
                for L in("Left Arm","Right Arm","Left Leg","Right Leg"): tr.setdefault((a+"."+L,0),[]).append((i,[x*1.5 for x in s["joints"][L]]))
    bad=[]
    for (n,k),s in tr.items():
        hit=[]
        for j in range(2,len(s)-1):
            if s[j][0]-s[j-2][0]!=2: continue
            d=max(abs((s[j][1][q]-s[j-1][1][q])-(s[j-1][1][q]-s[j-2][1][q])) for q in range(len(s[j][1])))
            if d>0.11: hit.append((round(s[j][0]/60,2),round(d,2)))
        if hit: bad.append((n,k,len(hit),sorted(hit,key=lambda h:-h[1])[:3]))
    if bad: print(b,*bad,sep="\n    ")
