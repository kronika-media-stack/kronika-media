import cv2, numpy as np
def save(n,bgr,a,rim=0):
    ys,xs=np.where(a>8); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    p=14; y0=max(0,y0-p);x0=max(0,x0-p); o=np.dstack([bgr,a])[y0:y1+p,x0:x1+p]
    cv2.imwrite(f'film/a/{n}.png',o); print(n,o.shape)
# petinju
def boxer(src,x0,x1,n,cut,tint,ty,add,sub):
    im=cv2.imread(src)[:,x0:x1]; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); ink=(g<150).astype(np.uint8)*255
    c=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
    c=cv2.copyMakeBorder(c,2,2,2,2,cv2.BORDER_CONSTANT,value=0); ff=c.copy(); cv2.floodFill(ff,None,(0,0),128)
    m=((ff!=128)*255).astype(np.uint8)[2:-2,2:-2]; m[cut:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    k,l,s,_=cv2.connectedComponentsWithStats(m); m=((l==1+s[1:,4].argmax())*255).astype(np.uint8)
    q=lambda p:[np.array([((x-x0/2.28)*2.28,(y-909)*2.28) for x,y in p]).astype(np.int32)]
    for p in add: cv2.fillPoly(m,q(p),255)
    for p in sub: cv2.fillPoly(m,q(p),0)
    m=cv2.GaussianBlur(m,(7,7),0)
    f=im.astype(float)/255; paper=np.array([198,226,240])/255.; col=f*paper
    H=im.shape[0]; yy=np.arange(H)[:,None]; w=np.clip((yy-ty[0])/14,0,1)*np.clip((ty[1]-yy)/14,0,1)
    col=col*(1-w[...,None])+f*(np.array(tint)/255.)*w[...,None]
    save(n,(col*255).astype(np.uint8),m)
a=cv2.imread('up_i_p062bc.png'); H,W=a.shape[:2]; k=W/1000
boxer('up_i_p062bc.png',0,int(542*k),'petinjuA',int(655*k),(58,62,205),(int(300*k),int(480*k)),[[(183,1210),(165,1270),(155,1330),(148,1385),(108,1410),(130,1440),(180,1425),(240,1358),(290,1308),(330,1215)]],[[(288,1312),(243,1362),(188,1430),(172,1465),(160,1492),(122,1535),(108,1572),(352,1575),(350,1505),(362,1465),(372,1440),(400,1385),(395,1372),(345,1330)],[(467,1400),(560,1400),(560,1610),(100,1610),(108,1575),(352,1543),(467,1540)]])
boxer('up_i_p062bc.png',int(548*k),W,'petinjuB',int(655*k),(150,120,40),(int(252*k),int(480*k)),[],[[(765,1295),(720,1325),(680,1350),(683,1400),(668,1480),(664,1530),(668,1590),(905,1590),(900,1540),(870,1470),(838,1410),(800,1385),(780,1340)],[(540,1470),(605,1470),(605,1528),(566,1550),(562,1595),(540,1595)],[(933,1480),(1010,1470),(1010,1610),(922,1610),(930,1550)]])
# ayam
r=cv2.imread('up_plate.png')[440:1440,1440:2400]; s=1.1455
P=np.array([(104,142),(150,86),(180,80),(217,93),(247,128),(278,160),(303,200),(318,260),(328,320),(340,360),(368,373),(402,388),(410,372),(425,340),(440,290),(470,215),(510,170),(570,143),(630,143),(690,168),(737,213),(762,268),(765,312),(752,352),(733,377),(738,330),(728,292),(712,320),(704,390),(684,450),(690,385),(683,342),(655,302),(622,285),(618,340),(612,400),(592,470),(562,512),(522,540),(482,560),(455,552),(440,567),(400,590),(360,610),(352,640),(337,680),(332,730),(347,780),(367,800),(332,802),(300,842),(290,817),(250,800),(300,783),(316,768),(316,680),(293,640),(285,622),(257,640),(247,660),(256,697),(223,670),(216,640),(235,618),(270,608),(253,582),(198,532),(138,472),(108,402),(96,330),(103,270),(138,230),(173,200),(181,165),(163,132)])*s
P=P.astype(np.int32); m=np.full(r.shape[:2],cv2.GC_BGD,np.uint8); z=np.zeros_like(m); cv2.fillPoly(z,[P],255)
out=cv2.dilate(z,np.ones((9,9))); inn=cv2.erode(z,np.ones((13,13))); m[out>0]=cv2.GC_PR_BGD; m[z>0]=cv2.GC_PR_FGD; m[inn>0]=cv2.GC_FGD
cv2.grabCut(r,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
al=(((m==1)|(m==3))*255).astype(np.uint8); al=cv2.morphologyEx(al,cv2.MORPH_OPEN,np.ones((5,5))); al=np.maximum(al,cv2.erode(z,np.ones((5,5))))
big=cv2.resize(r,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); al=cv2.GaussianBlur(cv2.resize(al,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),(9,9),0)
b=big.astype(float); b=np.clip((b-128)*1.12+132,0,255); save('ayam',b.astype(np.uint8),al)
# kapal: potongan kertas dari gravir BANTAM
g=cv2.imread('src/DSCN4578.jpg')[430:3150,120:4470]; f=4350/1700
L=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32); bg=cv2.GaussianBlur(cv2.dilate(cv2.resize(L,None,fx=.25,fy=.25),np.ones((25,25))),(0,0),20); bg=cv2.resize(bg,(L.shape[1],L.shape[0]))
n=np.clip((L/bg-.35)/.52,0,1); pap=(n[...,None]*np.array([196,224,238])+(1-n[...,None])*np.array([38,26,20])).astype(np.uint8)
S={'kapal1':[(165,780),(215,745),(238,735),(250,695),(298,650),(316,648),(320,690),(352,725),(400,738),(410,712),(427,712),(432,760),(492,800),(472,815),(500,872),(532,868),(470,915),(470,932),(400,966),(340,970),(260,932),(230,862),(192,852),(182,820)],
'kapal2':[(1090,700),(1085,640),(1110,590),(1180,558),(1240,573),(1252,645),(1300,637),(1367,648),(1367,730),(1402,765),(1480,698),(1610,713),(1690,648),(1698,662),(1592,780),(1542,842),(1562,900),(1575,955),(1500,962),(1400,988),(1300,977),(1200,952),(1150,872),(1108,800)],
'kapal3':[(303,600),(328,540),(343,530),(348,480),(383,450),(376,417),(400,418),(407,450),(440,465),(447,490),(478,480),(482,447),(497,445),(502,480),(530,490),(532,530),(567,560),(582,590),(574,652),(530,672),(460,682),(430,717),(400,717),(378,682),(338,662),(312,640)],
'kapal4':[(560,900),(640,935),(670,925),(605,835),(660,790),(684,768),(745,822),(700,868),(735,945),(765,940),(790,960),(812,985),(812,1030),(760,1037),(700,1012),(640,967)],
'kapal5':[(545,765),(556,745),(575,690),(600,672),(606,650),(618,680),(640,700),(650,745),(684,768),(745,820),(800,815),(735,870),(728,925),(660,920),(600,890),(560,850)]}
for k_,p in S.items():
    m=np.zeros(L.shape,np.uint8); cv2.fillPoly(m,[(np.array(p)*f).astype(np.int32)],255); m=cv2.GaussianBlur(m,(0,0),5); m=((m>110)*255).astype(np.uint8); save(k_,pap,cv2.GaussianBlur(m,(5,5),0))
# lantai kota 4K
c=cv2.imread('src/DSCN4880.jpg'); L=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32); bg=cv2.GaussianBlur(cv2.dilate(cv2.resize(L,None,fx=.25,fy=.25),np.ones((31,31))),(0,0),25); bg=cv2.resize(bg,(L.shape[1],L.shape[0])); n=np.clip((L/bg-.3)/.58,0,1)
pap=(n[...,None]*np.array([190,220,236])+(1-n[...,None])*np.array([36,26,22])).astype(np.uint8); cv2.imwrite('film/a/kota.jpg',pap[:3000,:4096],[1,90])
# titik rumah
ink=1-n[:3000,:4096]; bl=cv2.GaussianBlur(ink,(0,0),9); mx=(bl==cv2.dilate(bl,np.ones((33,33))))&(bl>.42)
poly=(np.array([(130,215),(420,200),(700,150),(1000,150),(1150,360),(1260,560),(1265,650),(800,590),(560,540),(200,530),(110,350)])*4608/1500).astype(np.int32); z=np.zeros(ink.shape,np.uint8); cv2.fillPoly(z,[poly],1)
ys,xs=np.where(mx&(z>0)); import json; json.dump([[int(x),int(y),round(float(bl[y,x]),2)] for x,y in zip(xs,ys)],open('film/a/rumah.json','w')); print('rumah',len(xs))
# panorama gunung
v=cv2.imread('src/DSCN4633.jpg'); L=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY).astype(np.float32); print(v.shape); n=np.clip((L/205-.28)/.6,0,1); pap=(n[...,None]*np.array([190,220,236])+(1-n[...,None])*np.array([36,26,22])).astype(np.uint8); cv2.imwrite('film/a/panorama.jpg',pap)
