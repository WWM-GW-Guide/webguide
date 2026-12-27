# 去掉战场地图上印死的字和图标，做战术图的干净底图。坐标是地图缩到 2000 宽时的像素
import cv2,numpy as np,sys
I=cv2.resize(cv2.imread(sys.argv[1]),(2860,2200),interpolation=cv2.INTER_AREA);k=1.43
out=I.copy();m=np.zeros(I.shape[:2],np.uint8)
def put(r,src):
    x0,y0,x1,y1=r;w=np.zeros((y1-y0,x1-x0),np.float32);w[5:-5,5:-5]=1;w=cv2.GaussianBlur(w,(0,0),2.5)[...,None]
    out[y0:y1,x0:x1]=(src.astype(np.float32)*w+out[y0:y1,x0:x1]*(1-w)).astype(np.uint8)
I_=lambda r:[int(v*k) for v in r]
def shift(r,dx,dy=0):
    x0,y0,x1,y1=I_(r);dx,dy=int(dx*k),int(dy*k);put((x0,y0,x1,y1),out[y0+dy:y1+dy,x0+dx:x1+dx].copy())
def rot(r,cx=1022,cy=779):   # 地图是 180° 点对称的，用对面那块转过来
    x0,y0,x1,y1=I_(r);X,Y=int(2*cx*k),int(2*cy*k);put((x0,y0,x1,y1),out[Y-y1:Y-y0,X-x1:X-x0][::-1,::-1].copy())
for y0,y1 in ((454,526),(1020,1092)):
    for a in (884,832,820): shift((a,y0,a+52,y1),936-a)
    for a in (1108,1160,1172-8): shift((a,y0,a+52,y1),1056-a)
for r,d in [((822,740,934,814),-268),((1100,740,1212,814),268)]: shift(r,d)
shift((988,544,1044,642),0,-98);shift((988,900,1044,1000),0,100)
for y in (470,1042): shift((686,y,760,y+46),240);shift((1286,y,1360,y+46),-240)
shift((686,748,760,796),-108);shift((1286,748,1360,796),108)
for y0,y1 in ((450,536),(1022,1108)): shift((752,y0,820,y1),182);shift((1224,y0,1294,y1),-182)
shift((752,726,820,814),-170);shift((1224,726,1294,814),170)
rot((950,670,1082,724));rot((480,700,552,746));rot((1480,698,1554,744))
for r,d in [((374,128,522,220),-150),((516,128,664,220),-290),((1384,134,1610,206),222),((410,1338,632,1410),-240),((1370,1352,1518,1446),290),((1512,1352,1662,1446),150)]: shift(r,d)
for r in [(290,728,455,845),(1580,728,1745,845),(50,0,505,118),(655,172,822,200),(1236,166,1390,204),(628,1360,812,1382),(1234,1364,1376,1404)]:
    x0,y0,x1,y1=I_(r);m[y0:y1,x0:x1]=255
out=cv2.inpaint(out,m,5,cv2.INPAINT_TELEA)
cv2.imwrite(sys.argv[2],out,[1,88])
