#!/usr/bin/env python3
"""Todas las pruebas, sobre una marca inventada recién construida. No se conecta a nada y no gasta. python3 pruebas/correr.py"""
import os,shutil,subprocess,sys,tempfile,zipfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp();mal=0
def corre(t,c,d):
    global mal
    r=subprocess.run(c,cwd=d,capture_output=True,text=True);s=(r.stdout+r.stderr).strip().splitlines()
    falla=r.returncode!=0 or any(x.startswith('MAL') for x in s);mal+=falla;print('MAL' if falla else 'OK ',t,'|',s[-1] if s else '')
    if falla: print('\n'.join(x for x in s if not x.startswith('OK'))[-3000:])
corre('Construir la marca de ejemplo',[sys.executable,'herramientas/construir.py','marca/marca.ejemplo.json','--salida',T+'/e','--paquetes','ZIP_A','ZIP_B','--tarea-produccion','trig_demo'],R)
for z,d in(('agente_ideas','i'),('motor','m')): zipfile.ZipFile(f'{T}/e/paquetes/{z}.zip').extractall(f'{T}/{d}')
shutil.copy(R+'/pruebas/produccion.py',T+'/m/pruebas_v3.py');shutil.copy(R+'/pruebas/ideas.py',T+'/i/pruebas_ideas.py');shutil.copy(R+'/pruebas/calendario.py',T+'/i/pruebas_calendario.py')
P=[sys.executable]
corre('Producción: aprobaciones, estilos, topes y paquete',P+['pruebas_v3.py'],T+'/m')
corre('Ideas: proponer, huecos y memoria',P+['pruebas_ideas.py'],T+'/i')
corre('Calendario: programar, mover y validar',P+['pruebas_calendario.py'],T+'/i')
corre('Variables: lectura, errores y claves secretas',P+['pruebas/variables.py'],R)
corre('Recorrido completo sobre las hojas plantilla',P+['pruebas/plantillas.py'],R)
corre('Los 21 puntos del diagnóstico de la 1.0',P+['pruebas/brechas_v1_1.py'],R)
corre('Criterio editorial y universalidad',P+['pruebas/editorial.py'],R)
corre('Actualizar y volver atrás, sin perder datos',P+['pruebas/versiones.py'],R)
corre('Cuatro marcas distintas, el mismo código',P+['pruebas/marcas.py'],R)
corre('Sumar un estilo sin tocar el motor',P+['pruebas/estilos.py'],R)
corre('Hoja maestra',P+['pruebas/maestra.py'],R)
if shutil.which('node'):
    corre('Publicador, con Google e Instagram simulados',['node','pruebas.js'],T+'/e/publicador');corre('Disparador',['node','pruebas.js'],T+'/e/disparador')
if '--todo' in sys.argv: corre('Rastros de otra marca o claves',P+['pruebas/limpio.py'],R)
shutil.rmtree(T,ignore_errors=True);print('TODO BIEN' if not mal else f'{mal} con problemas');sys.exit(bool(mal))
