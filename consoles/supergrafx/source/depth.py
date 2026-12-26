# depth.py : for every line of the four scenes, how far away is what is seen there (from the camera at the reference time)
import numpy as np,sys
def plane(y,z0,cy,pitch,zoom,hy): # camera height above the plane; line -> distance
    s=(y+.5)*2; a=(s-240)/zoom; # down
    t=np.tan(np.arctan(a)+pitch); return np.where(t>.001,(cy-hy)/np.maximum(t,.001),1e9)
Y=np.arange(240.)
def save(n,D,E=None): np.concatenate([D,E if E is not None else np.zeros(240)]).astype('<f4').tofile('/tmp/k/%s.depth'%n)
def ground(cy,h,pitch,zoom): a=((Y+.5)*2-240)/zoom; f=pitch*2*np.pi; s=np.sin(f)+a*np.cos(f); return np.where(s>.004,(cy-h)/np.maximum(s,.004),1e9)
# FLIGHT: the land; the people behind it at 122; the sky stands still at the top
D=np.minimum(ground(7,.3,-.032,370),122); E=np.zeros(240); top=130; D[:top]=-(top+1); E[:top]=np.arange(top)/top; save('f',D,E)
# RACE: the road, up to where it goes over the hill; the sky stands still
s=lambda t:np.sin(t*2*np.pi); z=np.arange(-9,120,.05); ry=1.4*s(z*.0119)+1.2; cy=5.4+0*1.4*s(-12*.0119); f=.017*2*np.pi; dz=z+13.5; up=ry-cy; dep=dz*np.cos(f)-up*np.sin(f); v=-(up*np.cos(f)+dz*np.sin(f)); line=(240+384*v/dep)/2
D=np.zeros(240); m=1e9
hi=line.min()
for y in range(240):
    k=np.where(line<=y+.5)[0]; D[y]=dep[k[0]] if len(k) else 0
t=int(np.where(D>0)[0][0]); print('road begins at line',t,D[t],D[239]); E=np.zeros(240); D[:t]=-(t+1); E[:t]=np.clip((np.arange(t)-(t-24))/24,0,1); save('r',D,E)
save('c',np.minimum(ground(4.7,.5,.008,451),23.2))
D=np.minimum(ground(5.2,0,-.003,416),20); D=np.maximum(D,15.1); D[205:]=np.interp(np.arange(205,240),[205,215,239],[15.1,12.5,9]); save('b',D)
