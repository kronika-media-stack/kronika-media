import cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(2)
# --- RealESRGAN anime_6B (RRDBNet) ---
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(1,6): setattr(s,f'conv{i}',nn.Conv2d(n+(i-1)*g,g if i<5 else n,3,1,1))
    def forward(s,x):
        f=[x]
        for i in range(1,5): f.append(F.leaky_relu(getattr(s,f'conv{i}')(torch.cat(f,1)),.2))
        return s.conv5(torch.cat(f,1))*.2+x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s,nb):
        super().__init__(); s.conv_first=nn.Conv2d(3,64,3,1,1); s.body=nn.Sequential(*[RRDB() for _ in range(nb)])
        for n in('conv_body','conv_up1','conv_up2','conv_hr'): setattr(s,n,nn.Conv2d(64,64,3,1,1))
        s.conv_last=nn.Conv2d(64,3,3,1,1)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2)
        f=s.conv_first(x); f=f+s.conv_body(s.body(f))
        f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2)))
        return s.conv_last(l(s.conv_hr(f)))
net=Net(6); net.load_state_dict(torch.load('RealESRGAN_x4plus_anime_6B.pth',map_location='cpu',weights_only=True)['params_ema']); net.eval()
def up(im,t=160,p=12):
    H,W=im.shape[:2]; out=np.zeros((H*4,W*4,3),np.uint8); q=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REFLECT)
    with torch.no_grad():
        for y in range(0,H,t):
            for x in range(0,W,t):
                h=min(t,H-y); w=min(t,W-x); a=q[y:y+h+2*p,x:x+w+2*p]
                r=net(torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]*255
                out[y*4:(y+h)*4,x*4:(x+w)*4]=r[p*4:(p+h)*4,p*4:(p+w)*4]
    return out
G='gb/pug1/59465-h/images/'
for n in('i_p062bc','i_p074bc'): cv2.imwrite(f'up_{n}.png',up(cv2.imread(G+n+'.jpg')))
pl=cv2.imread('gb/piper/38606-h/images/i_141.jpg'); cv2.imwrite('up_plate.png',up(pl))
print('ok')
