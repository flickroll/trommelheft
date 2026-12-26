#!/usr/bin/env python3
"""Schneidet und mischt docs/drums.wav aus den freien Quellsammlungen und trägt die Positionen (SP) in docs/index.html ein.

Vorher einmal tools/fetch_samples.sh ausführen. Nur nötig, wenn sich Klänge ändern sollen.
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np,librosa,soundfile as sf,json
from scipy.signal import butter,sosfilt
R='samples/world-percussion/samples/';SR=44100;D=R+'Darbuka/';C=R+'CajonFlamenco/';B=R+'Bongos/';H=R+'HighConga/'
# Datei(en), Tonhöhen-Faktor, Länge s, Pegel dB, Hochpass, Tiefpass, Höhenanhebung
M={'djembe':{'B':([D+f'doom_01_{x}.flac' for x in('02','06','03')],.57,.6,0,45,None,0),'T':([H+x for x in('v3_01_01.flac','v3_01_02.flac','v3_02_01.flac','v3_02_02.flac')],1.48,.38,-2,130,None,.4),'S':([D+f'pa_03_{x}.flac' for x in('02','07','05','01')],.86,.3,-1,200,None,.3)},
'bongos':{'M':([B+x for x in('1_02.flac','1_05.flac','1_03.flac')],1,.36,-1,150,None,.4),'H':([B+x for x in('2_02.flac','2_04.flac','2_06.flac')],.95,.42,0,100,None,.2),'S':([D+f'pa_03_{x}.flac' for x in('03','01','04')],1.2,.16,0,350,None,.2),'F':([B+x for x in('2_18.flac','2_19.flac','2_08.flac')],1.5,.1,-14,250,4500,0),'D':([B+x for x in('2_19.flac','2_18.flac')],1.05,.12,-13,150,2200,0)}}
sp=[np.zeros(200)];pos=200;idx={}
for i,ss in M.items():
    idx[i]={}
    for s,(fs,r,L,db,hp,lp,air) in ss.items():
        idx[i][s]=[]
        for f in fs:
            y,_=librosa.load(f,sr=int(round(SR/r)));o=max(0,np.argmax(np.abs(y)>.06*np.abs(y).max())-30)
            y=y[o:o+int(L*SR)].astype(float);y=np.pad(y,(0,max(0,int(.05*SR)-len(y))))
            y=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),y)
            if lp:y=sosfilt(butter(2,lp,fs=SR,output='sos'),y)
            if air:y=y+air*sosfilt(butter(1,2000,'high',fs=SR,output='sos'),y)
            n=len(y);k=int(n*.35);y[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2;y[:20]*=np.linspace(0,1,20)
            w=y+1.0*sosfilt(butter(1,900,'high',fs=SR,output='sos'),y)      # grobe Hörgewichtung
            y*=10**(db/20)*.17/np.sqrt((w[:int(.12*SR)]**2).mean());p=np.abs(y).max()
            y=np.where(np.abs(y)>.6,np.sign(y)*(.6+.38*np.tanh((np.abs(y)-.6)/.38)),y)
            idx[i][s].append([round(pos/SR,5),round(n/SR,4)]);print(i,s,f.split('/')[-1],'peak vor Begrenzung',round(p,2));sp+=[y,np.zeros(1500)];pos+=n+1500
CV='samples/VCSL/Idiophones/Struck Idiophones/Cajon/Cajon_';idx={'cajon':{},**idx}
bq=lambda y,l,h:sosfilt(butter(1,[l,h],'band',fs=SR,output='sos'),y)
hs=lambda y,f:sosfilt(butter(1,f,'high',fs=SR,output='sos'),y)
def cut(f,L,th=.06):
    y,_=librosa.load(f,sr=SR);o=max(0,np.argmax(np.abs(y)>th*np.abs(y).max())-30);y=y[o:o+int(L*SR)].astype(float);return y/np.abs(y).max()
CJ={'B':(['hit2_f_rr1','hit3_f_rr1','hit2_f_rr2','hit3_f_rr2'],.34,0),'S':(['hit1_fff_rr1','hit1_f_rr2','hit1_fff_rr2','hit1_f_rr1'],.26,0),'T':(['hit1_mp_rr1','hit1_mp_rr2','hit1_f_rr2'],.1,-14)}
for s,(ns,L,db) in CJ.items():
    idx['cajon'][s]=[]
    for q_,n in enumerate(ns):
        y=cut(CV+n+'.wav',L)
        if s=='B':
            y=sosfilt(butter(2,48,'high',fs=SR,output='sos'),y);sat=np.tanh(3*y);y=y+.45*bq(sat,170,500)+1.6*bq(y,1200,5000)   # Obertöne und Anschlag
        else:
            y=sosfilt(butter(2,150 if s=='S' else 260,'high',fs=SR,output='sos'),y);y=y-.35*bq(y,450,950)+2.2*hs(y,2500)
            k_=[28,30,32,33][q_%4];w=cut(f'samples/virtuosity_drums/Samples/snaremic/snare/snaremic_snare_center_vl{k_}.flac',L)   # Schnarrsaiten
            w=hs(hs(w,2200),2200)*np.exp(-np.arange(len(w))/SR/(.045 if s=='S' else .02));w/=np.abs(w).max();y=y/np.abs(y).max()+(.34 if s=='S' else .22)*w
        n_=len(y);k=int(n_*.4);y[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2;y[:12]*=np.linspace(0,1,12)
        z=y+hs(y,900);y*=10**(db/20)*.17/np.sqrt((z[:int(.12*SR)]**2).mean());p=np.abs(y).max()
        y=np.where(np.abs(y)>.6,np.sign(y)*(.6+.38*np.tanh((np.abs(y)-.6)/.38)),y);F=np.abs(np.fft.rfft(y,65536))**2;q=np.fft.rfftfreq(65536,1/SR)
        print('cajon',s,n,'pk',round(p,2),[round(10*np.log10(F[(q>=l)&(q<h)].sum()/F.sum()+1e-9)) for l,h in((20,120),(120,400),(400,2000),(2000,6000),(6000,20000))])
        idx['cajon'][s].append([round(pos/SR,5),round(n_/SR,4)]);sp+=[y,np.zeros(1500)];pos+=n_+1500
V='samples/virtuosity_drums/Samples/';idx['kit']={}
def mic(g,n,w):
    y=0
    for m,v in w.items():
        q,_=librosa.load(V+f'{m}/{g}/{m}_{g}_{n}.flac',sr=SR);q=q[:3*SR];q=np.pad(q,(0,3*SR-len(q)));y=y+v*q
    return y
KM={'kickmic':1,'oh':.5,'room':.3};SM={'snaremic':1,'oh':1,'room':.4};CM={'oh':1,'snaremic':.3};TM={'oh':1,'snaremic':.8}
KIT={'R':('ride',[f'ride_vl2_rr{i}' for i in(1,2,3,4)],{'oh':1,'mid':.4},1.15,-11,250),'H':('hh',[f'closed_vl3_rr{i}' for i in(1,2,3,4)],CM,.2,-11,350),'O':('hh',[f'open_vl3_rr{i}' for i in(1,2,3)],CM,.8,-9,300),'T':('htom',[f'center_vl{i}' for i in(12,13,14)],TM,.6,-2,70),'F':('ltom',[f'center_vl{i}' for i in(12,13,14)],TM,.75,-1,50),'S':('snare',[f'center_vl{i}' for i in(28,30,32,33)],SM,.42,0,110),'X':('snare',[f'crossstick_vl{i}' for i in(12,13,14)],SM,.22,-4,200),'G':('snare',[f'center_vl{i}' for i in(4,6,7)],SM,.2,-15,130),'K':('kick',[f'snoff_vl4_rr{i}' for i in(1,2,3,4)],KM,.45,0,38)}
for s,(g,ns,w,L,db,hp) in KIT.items():
    idx['kit'][s]=[]
    for n in ns:
        y=mic(g,n,w);o=max(0,np.argmax(np.abs(y)>.08*np.abs(y).max())-30);y=y[o:o+int(L*SR)].astype(float)
        y=sosfilt(butter(2,hp,'high',fs=SR,output='sos'),y);
        if s=='K':y=y+.8*sosfilt(butter(1,[1500,5000],'band',fs=SR,output='sos'),y)
        n_=len(y);k=int(n_*.4);y[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2;y[:20]*=np.linspace(0,1,20)
        z=y+sosfilt(butter(1,900,'high',fs=SR,output='sos'),y);y*=10**(db/20)*.17/np.sqrt((z[:int(.12*SR)]**2).mean());p=np.abs(y).max()
        y=np.where(np.abs(y)>.6,np.sign(y)*(.6+.38*np.tanh((np.abs(y)-.6)/.38)),y);F=np.abs(np.fft.rfft(y,65536))**2;q=np.fft.rfftfreq(65536,1/SR)
        print('kit',s,n,'pk',round(p,2),'Grundton',round(q[F.argmax()]),'Schwerpunkt',round((F*q).sum()/F.sum()))
        idx['kit'][s].append([round(pos/SR,5),round(n_/SR,4)]);sp+=[y,np.zeros(1500)];pos+=n_+1500
a=np.concatenate(sp);sf.write('docs/drums.wav',a,SR,subtype='PCM_16');page=open('docs/index.html').read();i=page.index('const SP=');j=page.index(';\n',i)
open('docs/index.html','w').write(page[:i]+'const SP='+json.dumps(idx,separators=(',',':'))+page[j:]);print(len(a)/SR,'s')
