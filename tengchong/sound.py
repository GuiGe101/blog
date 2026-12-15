"""Original 24-second instrumental sound design, synthesized at 48 kHz."""
import numpy as np, wave
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'_deps'))
from scipy.signal import butter, sosfilt

SR=48000
N=24*SR
rng=np.random.default_rng(154)
L=np.zeros(N,dtype=np.float64)
R=np.zeros(N,dtype=np.float64)
def add(buf,start,pan=0.,both=None):
    if both is None:both=(buf,buf)
    i=round(start*SR)
    if i>=N:return
    j=min(N,i+len(both[0]))
    if j<=i:return
    a=np.sqrt((1-pan)*.5)
    b=np.sqrt((1+pan)*.5)
    L[i:j]+=both[0][:j-i]*a
    R[i:j]+=both[1][:j-i]*b
def envdur(dur,attack=.3,release=.8):
    n=max(1,round(dur*SR));t=np.arange(n)/SR
    return np.minimum(1.,t/max(attack,.001))*np.minimum(1.,(dur-t)/max(release,.001))

def pad(f0,start,dur,amp,pan=0):
    t=np.arange(round(dur*SR))/SR
    e=envdur(dur,.9,1.35)
    mod=.1*np.sin(2*np.pi*.13*t)+.038*np.sin(2*np.pi*.071*t+1.1)
    buf=np.zeros(len(t))
    for harm,gain in [(1,1.),(2,.36),(3,.18),(4,.11),(5,.06),(6,.027)]:
        buf+=gain*np.sin(2*np.pi*f0*harm*t+mod*harm+.0007*harm*np.sin(t*.37*2*np.pi))
        buf+=gain*.15*np.sin(2*np.pi*f0*harm*1.0027*t+mod*harm)
    add(buf*e*amp,start,pan)

def bell(freq,start,amp=.14,decay=3.,pan=0.,bright=1.):
    dur=min(decay,24-start)
    if dur<=0:return
    t=np.arange(round(dur*SR))/SR
    e=(1-np.exp(-t*46))*np.exp(-t*(2.65/decay))
    phases=[0.,.17,.73,.39,.91]
    coeff=[1.,.49,.21,.12,.054]
    out=np.zeros(len(t))
    for j,(k,c) in enumerate(zip([1,2.756,5.404,8.933,13.34],coeff)):
        out+=c*bright*np.sin(2*np.pi*freq*k*t+phases[j])*np.exp(-t*(.43+.23*j)/decay*2.6)
    out+=.24*np.sin(2*np.pi*freq*t)*e
    add(out*e*amp,start,pan)

def thump(start,freq=56,amp=.15):
    dur=.82;t=np.arange(round(dur*SR))/SR
    pitch=freq*(1+.15*np.exp(-t*13.))
    phase=2*np.pi*np.cumsum(pitch)/SR
    out=np.sin(phase)*np.exp(-t*5.1)*(1-np.exp(-t*48.))
    click=rng.standard_normal(len(t))
    click=sosfilt(butter(2,900,fs=SR,output='sos'),click)*np.exp(-t*38.)
    add((out+click*.28)*amp,start,0.)

def swish(start,pan=0.,amt=.045):
    dur=.92
    t=np.arange(round(dur*SR))/SR
    n=rng.standard_normal(len(t))
    filt=sosfilt(butter(2,[260,4600],btype='bandpass',fs=SR,output='sos'),n)
    e=np.sin(np.pi*np.clip(t/dur,0,1))**1.8
    low=np.sin(2*np.pi*(128-48*t/dur)*t)
    add((filt*.7+low*.14)*e*amt,start,pan)
    bell(523.25,start+.13,.015,1.6,pan,.72)

# A slow, warm harmonic foundation. The bass notes use distinct voicings.
chords=[
    (0.,[73.42,110.,146.83,174.61,220.],.040),
    (5.8,[65.41,98.,130.81,164.81,196.],.039),
    (10.2,[58.27,87.31,116.54,146.83,174.61],.041),
    (14.8,[73.42,110.,146.83,174.61,220.],.039),
    (18.7,[82.41,123.47,164.81,196.,246.94],.038),
    (20.65,[73.42,110.,146.83,174.61,220.],.041)]
for st,notes,level in chords:
    end=min(24.,st+7.1)
    for j,f in enumerate(notes):pad(f,st,end-st,level*(1.15 if j==0 else .8),pan=(-.56+j*.27))

# Three-note wooden-bell motif changes material while keeping the same contour.
motif=[
    (1.05,293.66),(2.12,392.),(3.48,440.),(5.24,349.23),
    (6.55,261.63),(7.56,329.63),(8.79,392.),
    (10.27,293.66),(11.48,349.23),(12.92,440.),
    (14.32,392.),(15.55,329.63),(16.73,293.66),
    (18.12,261.63),(19.14,329.63),(20.17,392.),
    (21.37,440.),(22.52,587.33),(23.42,440.)]
for i,(st,f) in enumerate(motif):
    bell(f,st,.065 if st<20. else .083,2.25+(i%3)*.24,(-.42 if i%2 else .34),.80)

# Spacious, gentle bass pulses punctuate the cuts instead of a hard drum beat.
for st,amp in [(0.7,.08),(3.7,.085),(6.9,.10),(9.5,.075),(12.1,.085),(14.5,.11),(17.3,.08),(19.55,.1),(21.2,.12),(23.05,.1)]:
    thump(st,50.+5*np.sin(st),amp)
for i,st in enumerate([.95,4.25,7.36,9.91,12.4,14.08,16.36,18.36,20.05,21.86,23.]):
    swish(st,.65 if i%2 else -.67,.028 if st<20 else .022)

# Steam and rain are softly filtered as tonal texture; no recorded field samples.
noise=rng.standard_normal(N)
wind=sosfilt(butter(3,540,fs=SR,output='sos'),noise)
slow=np.sin(2*np.pi*np.arange(N)/SR*.047)*.17+np.sin(2*np.pi*np.arange(N)/SR*.083+2.1)*.13
L+=wind*.013*(.56+slow)
R+=np.roll(wind,183)*.012*(.55+slow)
for st in [5.95,6.55,7.17,7.93,9.12,11.07,13.38,13.91,18.92,19.47]:
    bell(float(rng.choice([659.25,783.99,987.77,1174.66])),st,.026,1.4,float(rng.uniform(-.8,.8)),.64)

# A restrained high shelf opens into the final wordmark, followed by a clean tail.
t=np.arange(N)/SR
fade=np.minimum(1.,t/.55)*np.minimum(1.,(24.-t)/1.1)
fade=np.maximum(fade,0.)*(.77+.23*np.sin(np.pi*np.clip(t/24.,0,1))**.65)
L*=fade;R*=fade
peak=max(np.max(np.abs(L)),np.max(np.abs(R)),1.e-9)
L*=.86/peak;R*=.86/peak
stereo=np.column_stack((L,R))
pcm=np.int16(np.clip(stereo,-1.,1.)*32767)
out=Path(__file__).parent/'cache'/'score.wav'
with wave.open(str(out),'wb') as wav:
    wav.setnchannels(2);wav.setsampwidth(2);wav.setframerate(SR)
    wav.writeframes(pcm.tobytes())
print(f'{out}: 24 s, 48 kHz stereo, {out.stat().st_size//1024} KiB')
