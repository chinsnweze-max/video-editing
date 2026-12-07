import numpy as np, wave, sys
SR=48000; rng=np.random.default_rng(11)
n=int(SR*0.55); t=np.arange(n)/SR
f=45+170*np.exp(-t*22); body=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
nz=rng.standard_normal(n)
# crack: band-limited noise burst via FFT filter
S=np.fft.rfft(nz); fr=np.fft.rfftfreq(n,1/SR); S[(fr<700)|(fr>7000)]=0; crack=np.fft.irfft(S,n)*np.exp(-t*90)
slap=np.fft.irfft(np.where((fr>120)&(fr<1500),np.fft.rfft(rng.standard_normal(n)),0),n)*np.exp(-t*30)
x=1.25*body+1.1*crack/ (np.abs(crack).max()+1e-9)+0.5*slap/(np.abs(slap).max()+1e-9)
x=np.tanh(2.6*x); x*=np.minimum(1,t/0.0008+0.0)  # hard attack
x/=np.abs(x).max(); x*=10**(-0.8/20)
w=wave.open(sys.argv[1],"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype("<i2").tobytes()); w.close()
