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
boxer('up_i_p062bc.png',0,int(542*k),'petinjuA',int(655*k),(58,62,205),(int(300*k),int(480*k)),[[(183,1210),(165,1270),(155,1330),(148,1385),(108,1410),(130,1440),(180,1425),(240,1358),(290,1308),(330,1215)]],[[(288,1312),(243,1362),(188,1430),(172,1465),(160,1492),(122,1535),(108,1572),(352,1575),(350,1505),(362,1465),(372,1440),(400,1385),(395,1372),(345,1330)],[(464,1412),(448,1440),(437,1470),(433,1490),(455,1510),(469,1520),(469,1541),(352,1543),(108,1575),(100,1610),(600,1610),(600,1400)]])
boxer('up_i_p062bc.png',int(548*k),W,'petinjuB',int(655*k),(150,120,40),(int(252*k),int(480*k)),[],[[(765,1295),(720,1325),(680,1350),(683,1400),(668,1480),(664,1530),(668,1590),(905,1590),(900,1540),(870,1470),(838,1410),(800,1385),(780,1340)],[(540,1470),(605,1470),(605,1528),(566,1550),(562,1595),(540,1595)],[(933,1480),(1010,1470),(1010,1610),(922,1610),(930,1550)]])
i=cv2.imread('film/a/petinjuA.png',-1); m=np.full(i.shape[:2],255,np.uint8)
for p in([(486,240),(440,290),(432,318),(455,314),(480,335),(499,375),(585,388),(620,380),(620,240)],[(366,222),(353,310),(328,365),(310,365),(310,222)]): cv2.fillPoly(m,[np.array(p)+[400,1000]],0)
i[...,3]=np.minimum(i[...,3],cv2.GaussianBlur(m,(5,5),0)); cv2.imwrite('film/a/petinjuA.png',i)
