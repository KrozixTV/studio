#!/usr/bin/env python3
"""Fabrique, pour chaque video de media/, une image d'attente (media/posters/<nom>.jpg, 640 px de large)
et une version de secours pour le studio (media/rv/<nom>.mp4, 720x1280, 1,5 Mbit/s maximum).
Le studio lit le vrai fichier ; la version de secours ne sert que si la connexion ne suit pas.
Les fichiers publies ne sont pas touches. Usage : python3 proxy.py <dossier media> [nom.mp4 ...]
Sans nom : ne refait pas ce qui existe deja. Avec des noms : refait ceux-la."""
import os,subprocess,sys
# Les videos sont en BT.709 (meme sans etiquette) ; un JPEG attend du BT.601 pleine plage.
POSTER=['-frames:v','1','-vf','scale=640:-2:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc:flags=lanczos,format=yuvj420p','-q:v','4']
LIGHT=['-vf','scale=720:-2:flags=lanczos','-c:v','libx264','-preset','medium','-crf','25','-maxrate','1500k','-bufsize','3M','-g','60','-pix_fmt','yuv420p','-profile:v','high',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','96k','-movflags','+faststart']
def run(args):subprocess.run(['ffmpeg','-v','error','-y']+args,check=False)
def build(media,names=None):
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
            if names or not os.path.exists(po):
                run(['-ss','1','-i',src]+POSTER+[po])
                if not os.path.exists(po) or os.path.getsize(po)==0:run(['-i',src]+POSTER+[po])
                out.append(po)
            if names or not os.path.exists(rv):
                run(['-i',src]+LIGHT+[rv]);out.append(rv)
    return out
if __name__=='__main__':
    print(len(build(sys.argv[1],sys.argv[2:] or None)),'fichiers crees')
