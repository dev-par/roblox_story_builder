"""Does a FINISHED looping mp4 give its restart away? Picture step, brightness, sharpness, pauses and loudness at the join.

    python bounce/tools/seam_check.py VIDEO.mp4
"""
import sys,subprocess,json,numpy as np,cv2
v=sys.argv[1]
print(subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,start_time,duration,nb_frames","-of","csv=p=0",v],capture_output=True,text=True).stdout)
c=cv2.VideoCapture(v);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA).astype(np.float32))
n=len(F);top=lambda f:f[:560]; cap=lambda f:f[590:660]
d=np.array([np.abs(top(F[(i+1)%n])-top(F[i])).mean() for i in range(n)])
print("frames",n,"| picture change at the join %.2f, the 5 before"%d[-1],d[-6:-1].round(2),"the 5 after",d[:5].round(2),"| whole video %.2f-%.2f"%(d.min(),d.max()))
b=np.array([f.mean() for f in F]);print("brightness last/first",b[-1].round(2),b[0].round(2))
# sharpness: does the first (key) frame look different in quality?
q=np.array([cv2.Laplacian(top(f).mean(2),cv2.CV_32F).var() for f in F]);print("sharpness last 3",q[-3:].round(0),"first 3",q[:3].round(0))
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",v,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32)
print("audio seconds %.4f"%(len(a)/48000),"| sample step at join %.5f"%abs(a[0]-a[-1]))
h=480;e=np.array([np.sqrt((a[k:k+h]**2).mean()) for k in range(0,len(a)-h+1,h)]);on=e>e.max()*.04
on2=np.r_[on,on];st=None;g=[]
for k,x in enumerate(on2):
    if not x and st is None:st=k
    if x and st is not None:
        if k-st>=4 and st<len(on): g.append((round(st/100,2),(k-st)*10))
        st=None
print("pauses (start s, ms); the join is the one near %.2f:"%(len(a)/48000),g)
for s in (-1.0,-.5):print("loud last",-s,"s %.3f"%np.sqrt((a[int(s*48000):]**2).mean()),end=" ")
print("first 0.5/1 s %.3f %.3f"%tuple(np.sqrt((a[:int(s*48000)]**2).mean()) for s in (.5,1)), "quiet floor %.5f"%e.min())
