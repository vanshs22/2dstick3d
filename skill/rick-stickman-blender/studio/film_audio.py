"""film_audio: measured sound facts of a reference film. python3 film_audio.py <video> <film_dir> <words.json> (run after film_analysis.py build)."""
import subprocess,sys,re,numpy as np,csv,json
sys.path.insert(0,__file__.rsplit('/',1)[0]); import film_analysis as fa
v,d,w=sys.argv[1:4]
o=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1]
g=lambda p:float(re.search(p,o).group(1))
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',v,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
W=fa.load_words(w); hop=160; E=20*np.log10(np.sqrt(np.convolve(a**2,np.ones(400)/400,'same')[::hop])+1e-6); t=np.arange(len(E))*.01
sp=np.zeros(len(E),bool)
for _,s,e in W: sp[(t>=s-.03)&(t<=e+.03)]=1
gaps=[(round(x[2],2),round(y[1]-x[2],2)) for x,y in zip(W,W[1:]) if y[1]-x[2]>.25]
R=list(csv.DictReader(open(f'{d}/shot_breakdown.csv'))); S=np.fft.rfft
def hf(s,e):
    x=a[int(s*16000):int(e*16000)]; 
    if len(x)<800:return 0
    P=np.abs(S(x*np.hanning(len(x))))**2; f=np.fft.rfftfreq(len(x),1/16000); return P[f>3000].sum()/P.sum()
c=[float(r['start']) for r in R if float(r['start'])>0]; 
rise=[float(np.max(E[int(x*100):int(x*100)+15])-np.median(E[max(0,int(x*100)-25):int(x*100)-3])) for x in c]
r=dict(lufs_i=g(r'I:\s+(-?[\d.]+)'),lra=g(r'LRA:\s+([\d.]+)'),true_peak_db=g(r'Peak:\s+(-?[\d.]+)'),speech_db=round(float(np.median(E[sp])),1),between_words_db=round(float(np.median(E[~sp])),1),speech_share=round(float(sp.mean()),2),first_word_s=W[0][1],last_word_end_s=W[-1][2],film_end_s=round(len(a)/16000,2),pauses_over_0_25s=gaps,median_level_rise_db_in_150ms_after_a_framing_change=round(float(np.median(rise)),1),low_noise_floor_db=round(float(np.percentile(E,3)),1))
json.dump(r,open(f'{d}/audio_metrics.json','w'),indent=1); print(d,json.dumps(r))
