import math,time
import numpy as np

class Vision:
    def __init__(self,camera,depth,device,weights):
        from ultralytics import YOLO
        self.camera=camera; self.depth=depth; self.device=device
        self.model=YOLO(weights); self.w=camera.getWidth(); self.h=camera.getHeight()
        self.fx=self.w/(2*math.tan(camera.getFov()/2))
        if (depth.getWidth(),depth.getHeight())!=(self.w,self.h): raise RuntimeError('RGB/depth resolution mismatch')
    def detect(self,label):
        rgb=np.frombuffer(self.camera.getImage(),dtype=np.uint8).reshape(self.h,self.w,4)[:,:,:3].copy()
        depth=np.asarray(self.depth.getRangeImage(),dtype=np.float32).reshape(self.h,self.w)
        t=time.perf_counter(); result=self.model.predict(rgb,device=self.device,imgsz=416,conf=.25,verbose=False)[0]; ms=(time.perf_counter()-t)*1000
        candidates=[]
        for b in result.boxes:
            cls=result.names[int(b.cls.item())]
            x1,y1,x2,y2=map(float,b.xyxy[0].tolist()); cx=(x1+x2)/2; cy=(y1+y2)/2
            # central patch, robust near percentile; not ground-truth distance.
            l=max(0,int(cx-(x2-x1)*.23)); r=min(self.w,int(cx+(x2-x1)*.23)+1)
            u=max(0,int(cy-(y2-y1)*.23)); d=min(self.h,int(cy+(y2-y1)*.23)+1)
            patch=depth[u:d,l:r]; vals=patch[np.isfinite(patch)&(patch>.1)&(patch<7.9)]
            dist=float(np.percentile(vals,25)) if vals.size>=5 else None
            candidates.append({'class':cls,'confidence':float(b.conf.item()),'x1':x1,'y1':y1,'x2':x2,'y2':y2,'bearing':math.atan((cx-self.w/2)/self.fx),'depth_m':dist})
        matches=[x for x in candidates if x['class']==label]; best=max(matches,key=lambda x:x['confidence'],default=None)
        return best,candidates,ms,rgb

    @staticmethod
    def annotate(image,box):
        import cv2
        img=image.copy(); x1,y1,x2,y2=(int(box[k]) for k in ('x1','y1','x2','y2'))
        cv2.rectangle(img,(x1,y1),(x2,y2),(0,255,0),2)
        d=box['depth_m']; label=f"{box['class']} {box['confidence']:.2f} " + (f"{d:.2f} m" if d is not None else 'depth N/A')
        cv2.putText(img,label,(max(0,x1),max(13,y1-5)),cv2.FONT_HERSHEY_SIMPLEX,.38,(0,255,0),1,cv2.LINE_AA); return img
