"""Motion strip: python bounce/tools/motion_strip.py <clipdir> <beat> <out.jpg> [step=6] [cols=10] [a-b]  (frames left to right, to judge movement)"""
import sys,glob,cv2,numpy as np
clip,b,out=sys.argv[1:4];st=int(sys.argv[4]) if len(sys.argv)>4 else 6;cols=int(sys.argv[5]) if len(sys.argv)>5 else 10
fs=sorted(glob.glob("%s/segs/%s/frames/*.png"%(clip,b)))
if len(sys.argv)>6: a,c=map(int,sys.argv[6].split("-")); fs=fs[a-1:c]; off=a
else: off=1
T=[]
for i in range(0,len(fs),st):
    im=cv2.resize(cv2.imread(fs[i]),(180,320));cv2.putText(im,str(i+off),(4,14),0,.45,(0,255,255),1);T.append(im)
while len(T)%cols:T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]))
