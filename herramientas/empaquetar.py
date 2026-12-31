#!/usr/bin/env python3
"""Deja dist/motor-de-contenido.plugin: el repositorio completo en un archivo para subir a Claude."""
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/herramientas')
import shutil,tempfile
from construir import comprimir
T=tempfile.mkdtemp()+'/p'
shutil.copytree(R,T,ignore=lambda d,n:[x for x in n if x in('.git','dist','entregas','node_modules','__pycache__','salida','bundle','marca.json') or (d.endswith('/src') and x=='data') or x.startswith('.env')])
os.makedirs(R+'/dist',exist_ok=True);Z=R+'/dist/motor-de-contenido.plugin'
h=comprimir(T,Z)
import zipfile
z=zipfile.ZipFile(Z,'a')
if '.claude-plugin/plugin.json' not in z.namelist():
    for n in('plugin.json','marketplace.json'): z.write(f'{T}/.claude-plugin/{n}','.claude-plugin/'+n)
    z.write(T+'/.gitignore','.gitignore')
z.close();print('Listo:',Z,round(os.path.getsize(Z)/1e6,1),'MB',len(zipfile.ZipFile(Z).namelist()),'archivos')
