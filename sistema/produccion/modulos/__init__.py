"""Estilos audiovisuales disponibles. Cada carpeta con modulo.json es un estilo: agregar uno es agregar su carpeta, sin tocar V1 ni este archivo."""
import json,os
_D=os.path.dirname(os.path.abspath(__file__))
def todos():
    r={}
    for c in sorted(os.listdir(_D)):
        f=f'{_D}/{c}/modulo.json'
        if os.path.isfile(f): m=json.load(open(f,encoding='utf-8'));r[m['nombre']]=m
    return r
