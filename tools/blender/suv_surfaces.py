import pathlib
import struct
import zlib

import numpy as np


NAME = "ASH_ArmoredSUV_Finish"
TILE = 512
SURFACES = [
    ((44,54,55),.295,.32,2),
    ((26,29,30),.55,.02,3),
    ((42,42,41),.815,0,6),
    ((181,186,184),.255,.91,4),
    ((86,91,92),.33,.79,3),
    ((50,47,45),.51,.01,6),
    ((69,66,61),.65,.01,5),
    ((232,124,39),.26,.15,4),
    ((175,23,19),.19,.12,3),
    ((11,15,18),.36,.1,1),
    ((235,244,249),.145,.25,1),
    ((95,55,34),.215,.06,2),
    ((21,30,37),.29,.04,0),
    ((10,17,22),.28,.05,0),
    ((19,21,21),.61,.14,2),
    ((115,86,60),.49,.02,4)
]


def png(path, rgba):
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    h,w,_=rgba.shape
    raw=b"".join(b"\0"+row.tobytes() for row in rgba)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw,5))+chunk(b"IEND",b""))


def displays(rgb, index, x, y):
    a=x-.5
    b=y-.5
    r=np.hypot(a,b)
    if index==13:
        ang=(np.arctan2(-a,b)+np.pi*2)%(np.pi*2)
        rgb[(r>.37)&(r<.382)]=(57,72,76)
        t=(ang-.63)/5.023
        zone=(t>=0)&(t<=1)
        rgb[zone&(r>.39)&(r<.42)&(t>.79)]=(223,83,41)
        rgb[zone&(r>.316)&(r<.381)&(np.abs((t*10+.5)%1-.5)<.029)]=(236,242,241)
        rgb[zone&(r>.35)&(r<.38)&(np.abs((t*50+.5)%1-.5)<.075)]=(199,216,218)
        for num,bits in enumerate((0x7b6f,0x2492,0x73e7,0x73cf,0x5bc9,0x79cf,0x79ef,0x7249,0x7bef,0x7bcf)):
            theta=.63+num*.5023
            cx=-.26*np.sin(theta)
            cy=.26*np.cos(theta)
            for cell in range(15):
                if bits & (1<<(14-cell)):
                    rgb[(np.abs(a-cx-(cell%3-1)*.012)<.0061)&(np.abs(b-cy-(cell//3-2)*.012)<.0061)]=(210,221,222)
        rgb[r<.046]=(91,104,108)
        rgb[r<.035]=(25,28,30)
        rgb[(np.abs(a)<.114)&(b>.145)&(b<.22)]=(35,53,56)
        for i in range(5):
            rgb[(np.abs(a+.078-i*.038)<.013)&(b>.166)&(b<.196)]=(144,204,205)
    else:
        rgb[(x% .071<.002)|(y%.11<.003)]=(38,52,58)
        for i in range(14):
            line=y-.067*i-.054*np.sin(14*x+i*.42)-.038*np.cos(21*x+i*.31)
            rgb[np.abs(line)<.0025]=(58,77,74)
        river=x-.709-.073*np.sin(7*y)-.015*np.cos(27*y)
        rgb[np.abs(river)<.029]=(37,88,119)
        road=y-.48-.161*np.sin(x*6.8)-.023*np.cos(25*x)
        rgb[np.abs(road)<.025]=(14,20,25)
        rgb[np.abs(road)<.011]=(241,153,62)
        rgb[(np.abs(a)<.008)&(np.abs(b)<.107)|(np.abs(a)<.067)&(np.abs(b)<.012)]=(230,239,240)
        rgb[(r<.061)&(r>.051)]=(247,251,242)
        rgb[(x<.116)|(y<.091)|(y>.922)]=(9,15,19)
        for i in range(4):
            rgb[(np.abs(x-.065)<.017)&(np.abs(y-.2-i*.19)<.03)]=(160,211,213) if i else (252,162,63)
        for i in range(10):
            rgb[(np.abs(x-.17-i*.07)<.025)&(np.abs(y-.95)<.008)]=(92,158,168)


def generate(directory):
    directory.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(8149)
    bcr=np.empty((4*TILE,4*TILE,4),np.uint8)
    nmo=np.empty_like(bcr)
    y,x=np.mgrid[0:TILE,0:TILE]/TILE
    for i,(base,rough,metal,grain) in enumerate(SURFACES):
        noise=rng.standard_normal(x.shape)
        coarse=sum(np.sin(x*f+rng.random()*6)*np.sin(y*(f+3)+rng.random()*6) for f in (12,29,55,121))
        value=(.52*noise+.38*coarse)*grain
        h=noise*.008
        ao=np.ones_like(x)
        if i in (3,4):
            value+=rng.normal(0,3,(TILE,1))
        if i in (2,5,6,15):
            h=noise*.044+.12*coarse
        if i==6:
            holes=np.hypot((x*34+.5*(y*30//1))%1-.5,(y*30)%1-.5)<.205
            h[holes]-=.74
            ao[holes]=.45
            value[holes]-=31
        if i==14:
            u=(x*20)%1-.5
            v=(y*12)%1-.5
            edge=np.minimum(np.abs(u)+np.abs(v),1-np.abs(u)-np.abs(v))
            h=np.clip((.109-edge)*16,0,1)
            value+=h*29-10
            ao=.57+.43*h
        if i in (7,8,10):
            h=.17*np.sin(2*np.pi*52*x)+.07*np.cos(2*np.pi*30*y)
            value+=h*37
        rgb=np.array(base)+value[...,None]
        if i==11:
            w=y+.035*np.sin(x*11+y*15)+.018*np.sin(x*21+y*23)+.011*coarse
            grain=13*np.sin(175*w)+8*np.sin(362*w)+5*np.sin(825*w)+7*coarse
            rgb+=grain[...,None]*.67*np.array([1,.67,.4])
        if i in (12,13):
            displays(rgb,i,x,y)
        dy,dx=np.gradient(h)
        region=np.s_[i//4*TILE:(i//4+1)*TILE,i%4*TILE:(i%4+1)*TILE]
        bcr[region]=np.clip(np.dstack((rgb,rough*255+value*1.1)),0,255)
        nmo[region]=np.clip(np.dstack((128-dx*103,128-dy*103,np.full_like(x,metal*255),ao*255)),0,255)
    for suffix,data in (("BCR",bcr),("NMO",nmo)):
        png(directory/f"{NAME}_{suffix}.png",data)


if __name__=="__main__":
    generate(pathlib.Path(__file__).resolve().parents[2]/"Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data")
