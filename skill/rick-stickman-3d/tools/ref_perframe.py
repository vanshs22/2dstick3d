import cv2,sys,json,numpy as np,glob
U='/root/.claude/uploads/5e1c497f-ebbe-506a-a6e6-8c7f1a7c9297/'
k=sys.argv[1]; v=glob.glob(U+k+'*.mp4')[0]
cap=cv2.VideoCapture(v); fps=cap.get(5); rows=[]; prev=None; i=0
orb=cv2.ORB_create(300)
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,(180,320)),cv2.COLOR_BGR2GRAY)
    hsv=cv2.cvtColor(cv2.resize(f,(180,320)),cv2.COLOR_BGR2HSV)
    lap=cv2.Laplacian(g,cv2.CV_64F); top=lap[:100].var(); mid=lap[110:210].var(); bot=lap[220:].var()
    r=dict(i=i,t=round(i/fps,3),lum=float(g.mean()),sat=float(hsv[...,1].mean()),warm=float((f[...,2].astype(float)-f[...,0]).mean()),
      sharp_c=float(mid),sharp_edge=float((top+bot)/2))
    if prev is not None:
        d=cv2.absdiff(g,prev); r['diff']=float(d.mean())
        sh,_=cv2.phaseCorrelate(np.float32(prev),np.float32(g)); r['dx']=sh[0]; r['dy']=sh[1]
        # zoom via log-polar-free: scale estimate by feature flow
        p0=cv2.goodFeaturesToTrack(prev,80,0.01,5)
        z=0
        if p0 is not None and len(p0)>12:
            p1,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p0,None)
            m=st.ravel()==1
            if m.sum()>10:
                a=p0[m].reshape(-1,2)-[90,160]; b=p1[m].reshape(-1,2)-[90,160]
                na=np.linalg.norm(a,axis=1); nb=np.linalg.norm(b,axis=1); ok2=na>15
                if ok2.sum()>8: z=float(np.median(nb[ok2]/na[ok2])-1)
        r['zoom']=z
    rows.append(r); prev=g; i+=1
json.dump(dict(fps=fps,n=i,rows=rows),open(f'pf/{k}.json','w'))
print(k,i,'frames',fps)
