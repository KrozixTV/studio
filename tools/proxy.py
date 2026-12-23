#!/usr/bin/env python3
"""Fabrique, pour chaque video de media/, une image d'attente (media/posters/<nom>.jpg)
et une version legere pour la revue du studio (media/rv/<nom>.mp4, 540x960, ~500 kbit/s).
Les fichiers publies ne sont pas touches. Usage : python3 proxy.py <dossier media> [nom.mp4 ...]
Ne refait pas ce qui existe deja."""
import os,subprocess,sys
def build(media,names=None):
    os.makedirs(media+'/posters',exist_ok=True);os.makedirs(media+'/rv',exist_ok=True)
    out=[]
    for root,_,fs in os.walk(media):
        if '/posters' in root or '/rv' in root:continue
        for f in fs:
            if not f.endswith('.mp4'):continue
            rel=os.path.relpath(os.path.join(root,f),media)
            if names and rel not in names and f not in names:continue
            src=os.path.join(media,rel)
            po=os.path.join(media,'posters',rel[:-4]+'.jpg');rv=os.path.join(media,'rv',rel)
            for d in (os.path.dirname(po),os.path.dirname(rv)):os.makedirs(d,exist_ok=True)
            if not os.path.exists(po):
                subprocess.run(['ffmpeg','-v','error','-y','-ss','1','-i',src,'-frames:v','1','-vf','scale=240:-2','-q:v','7',po],check=False)
                if not os.path.exists(po) or os.path.getsize(po)==0:
                    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-frames:v','1','-vf','scale=240:-2','-q:v','7',po],check=False)
                out.append(po)
            if not os.path.exists(rv):
                subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf','scale=540:-2','-c:v','libx264','-preset','veryfast','-crf','33','-maxrate','500k','-bufsize','1000k','-g','30','-r','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','48k','-ac','1','-movflags','+faststart',rv],check=False)
                out.append(rv)
    return out
if __name__=='__main__':
    print(len(build(sys.argv[1],sys.argv[2:] or None)),'fichiers crees')
