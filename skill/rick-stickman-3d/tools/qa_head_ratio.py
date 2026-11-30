#!/usr/bin/env python3
"""Head-size QA: per frame, the width of the largest round white head as a share of the frame width; prints the share of frames with no head / small / medium / big / huge.
  python3 tools/qa_head_ratio.py <video.mp4> [per_frame_out.json]
Reference ranges (4 Rick-style shorts, 7418 frames): no head 45-56 %, head > 0.3 W only 2-4 %, median head 0.08-0.12 W."""
import cv2,sys,glob,json,numpy as np
src=sys.argv[1]; v=src
c=cv2.VideoCapture(v); out=[]; i=0
while True:
    ok,f=c.read()
    if not ok: break
    s=cv2.resize(f,(216,384)); hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
    m=((hsv[...,1]<70)&(hsv[...,2]>165)).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); best=0;cy=-1
    for k in cs:
        a=cv2.contourArea(k)
        if a<80: continue
        p=cv2.arcLength(k,True); circ=4*np.pi*a/(p*p+1e-6); x,y,w,h=cv2.boundingRect(k)
        if circ>0.6 and 0.7<w/h<1.35 and a>best: best=a; d=(w+h)/2; cy=y+h/2
    out.append((best and d/216, cy/384 if best else -1))
if len(sys.argv)>2: json.dump(out,open(sys.argv[2],'w'))
a=np.array([o[0] for o in out]); n=len(a)
print(src[-12:], n,'frames  no-head %.0f%%  small<.12 %.0f%%  med .12-.3 %.0f%%  big .3-.5 %.0f%%  huge>.5 %.0f%%  median(with head) %.2f'%(100*np.mean(a==0),100*np.mean((a>0)&(a<.12)),100*np.mean((a>=.12)&(a<.3)),100*np.mean((a>=.3)&(a<.5)),100*np.mean(a>=.5),np.median(a[a>0])))
