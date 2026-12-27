# 去掉战场地图上印死的字和图标（野怪也去掉），做战术图的干净底图。需要 opencv-contrib-python-headless。
# 用法：python3 clean_map.py ../../images/maps/gvg-map-marked.jpg ../../images/maps/gvg-map-clean.jpg
# 坐标是地图缩到 2000 宽时的像素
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
# 上路下路：拿名字旁边那一小段干净路面一段一段铺过去，再铺塔和塔名
for y0,y1 in ((452,528),(1018,1094)):
    for a in (892,846,816): shift((a,y0,a+48,y1),950-a)
    for a in (1096,1142,1172): shift((a,y0,a+48,y1),1045-a)
for r,d in [((822,740,934,814),-268),((1100,740,1212,814),268)]: shift(r,d)
shift((988,544,1044,642),0,-98);shift((988,900,1044,1000),0,100)
for y in (470,1042):
    for a in (724,686): shift((a,y,a+42,y+46),846-a);shift((2002-a,y,2044-a,y+46),1156-2002+a)
shift((686,748,760,796),-108);shift((1286,748,1360,796),108)
for y0,y1 in ((450,536),(1022,1108)):
    for a in (782,750): shift((a,y0,a+40,y1),846-a);shift((2006-a,y0,2046-a,y1),1156-2006+a)
shift((752,726,820,814),-170);shift((1224,726,1294,814),170)
rot((950,670,1082,724));rot((480,700,552,746));rot((1480,698,1554,744))
for n in range(4): shift((332,727+n*33,460,763+n*33),0,-33);shift((1582,727+n*33,1712,763+n*33),0,-33)
for r,d in [((374,128,522,220),-150),((516,128,664,220),-290),((1384,134,1610,206),222),((410,1338,632,1410),-240),((1370,1352,1518,1446),290),((1512,1352,1662,1446),150)]: shift(r,d)
for r in [(290,728,333,845),(1711,728,1745,845),(50,0,505,118),(655,172,822,200),(1236,166,1390,204),(628,1360,812,1382),(1234,1364,1376,1404)]:
    x0,y0,x1,y1=I_(r);m[y0:y1,x0:x1]=255
out=cv2.inpaint(out,m,5,cv2.INPAINT_TELEA)
MOB=np.array([[190,96],[236,132],[236,140],[222,148],[224,166],[238,172],[238,214],[142,214],[142,172],[156,166],[158,148],[144,140],[144,132]])
# 填完以后再修路面的小块：第几只、目标框（相对野怪中心）、从哪偏移拷过来
FIX=[(0,(-2,-48,32,-18),0,45),(1,(0,-48,32,-18),0,45),(2,(-34,16,48,50),-85,0),(5,(-26,-8,16,12),0,-28),(6,(-48,38,46,78),-98,0),(7,(-52,38,8,80),-60,0),(6,(-46,-18,20,40),108,-57),(6,(14,-18,58,40),70,-57),(5,(-8,-36,30,14),-47,0),(5,(-8,8,30,66),0,-44)]
for n,(x,y) in enumerate([(733,672),(900,672),(1144,608),(1304,672),(733,898),(900,973),(1144,898),(1304,898)]):
    X,Y=int(x*k),int(y*k);p=out[Y-150:Y+150,X-190:X+190];q=np.full(p.shape[:2],255,np.uint8);cv2.fillPoly(q,[MOB],0);q=cv2.erode(q,np.ones((3,3)))
    d=np.zeros_like(p);cv2.xphoto.inpaint(cv2.cvtColor(p,cv2.COLOR_BGR2Lab),q,d,cv2.xphoto.INPAINT_SHIFTMAP);out[Y-150:Y+150,X-190:X+190]=cv2.cvtColor(d,cv2.COLOR_Lab2BGR)
    if n==7: cv2.fillPoly(out,[np.array([[4,44],[40,38],[62,20],[80,34],[52,60],[4,68]])+(X,Y)],(250,252,253),cv2.LINE_AA)
    for m_,(a,b,c,e),dx,dy in FIX:
        if m_==n: put((X+a,Y+b,X+c,Y+e),out[Y+b+dy:Y+e+dy,X+a+dx:X+c+dx].copy())
cv2.imwrite(sys.argv[2],out,[1,88])
