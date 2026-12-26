"""lab.py : colours as the eye sees them (Oklab), color differences count CH times"""
import os,numpy as np
CH=float(os.environ.get("CH","2.2"))
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    m=c@np.array([[.4122,.2119,.0883],[.5363,.6807,.2817],[.0514,.1074,.6300]]); m=np.cbrt(np.maximum(m,0))
    o=m@np.array([[.2105,1.9780,.0259],[.7936,-2.4286,.7828],[-.0041,.4506,-.8087]]); return o*np.array([1,CH,CH])*100
