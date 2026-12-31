// Simula Google Sheets y la API. No se conecta a nada. node pruebas_disparador.js
const fs=require('fs'),vm=require('vm');let n=0,ok=0;const ver=(t,c)=>{n++;ok+=!!c;console.log(c?'OK ':'MAL',t)};
const G='🟢 APROBADO',Y='🟡 PENDIENTE',R='🔴 RECHAZADO';
function mundo(){
 const now={t:Date.parse('2026-12-29T18:00:00Z')},llam=[],mail=[],P={TOKEN_TAREA:'x'};let cod=200,alDormir=null;
 class Hoja{constructor(n,v){this.n=n;this.v=v}getName(){return this.n}getLastRow(){return this.v.length}getParent(){return base}getDataRange(){return this.r(1,1,this.v.length,Math.max(...this.v.map(f=>f.length)))}
  r(f,c,nf=1,nc=1){const s=this;return{getSheet:()=>s,getRow:()=>f,getColumn:()=>c,getNumRows:()=>nf,getNumColumns:()=>nc,getDisplayValue:()=>String((s.v[f-1]||[])[c-1]??''),getDisplayValues:()=>Array.from({length:nf},(_,i)=>Array.from({length:nc},(_,k)=>String((s.v[f-1+i]||[])[c-1+k]??''))),setFormula:x=>{(s.fx=s.fx||{})[f]=x},setValue:x=>{while(s.v.length<f)s.v.push([]);s.v[f-1][c-1]=x}}}
  getRange(a,b){if(typeof a==='string')return a==='B4'?this.r(4,2):this.r(8,1,7,5);return this.r(a,b)}}
 const lib=h=>({getSheetByName:n=>h[n]});
 const ids=['W1','W2','W3','W4','W5','W6','W7'].map(x=>'IDEA-'+x);
 const H={'Ideas':new Hoja('Ideas',[['ID','Estado','Enlace publicado','Avance','Video final'],...ids.map(i=>[i,Y,'','','']),['IDEA-SUELTA',Y,'','','']]),
  'Aprobar semana':new Hoja('Aprobar semana',[['t'],[],[],['Última',''],[],[],['ID idea','','','','Estado'],...ids.map(i=>[i,'','','',Y])]),
  'Plan semanal':new Hoja('Plan semanal',[['Fecha de publicación','ID idea','Decisión','Estado'],...ids.map((i,k)=>['2027-01-0'+(k+1),i,'Pendiente','Propuesta'])])};
 const C={'Decisiones':new Hoja('Decisiones',[['ID','Aplica a','Estado','Tipo','Publication ID']]),'Calendario':new Hoja('Calendario',[['Publication ID','Tipo de registro','Estado','Idea de origen','Archivo multimedia','URL de publicación']]),
  'Estado del proyecto':new Hoja('E',[['G','E','V'],['I','Candado de producción','LIBRE']])};
 const base=lib(H),cal=lib(C),trig=[];
 const fmt=(d,f)=>{const x=new Date(d.getTime()-5*36e5).toISOString();return f==='yyyy-MM-dd'?x.slice(0,10):x.slice(0,10)+' '+x.slice(11,16)};
 class D extends Date{constructor(...a){a.length?super(...a):super(now.t)}static now(){return now.t}}
 const cx={console:{log(){}},Date:D,Math,SpreadsheetApp:{getActive:()=>base,openById:()=>cal,flush(){}},Utilities:{sleep:ms=>{now.t+=ms;const f=alDormir;alDormir=null;f&&f()},formatDate:(d,z,f)=>fmt(d,f)},
  PropertiesService:{getScriptProperties:()=>({getProperty:k=>P[k]??null,setProperty:(k,v)=>{P[k]=v}})},LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
  UrlFetchApp:{fetch:(u,o)=>{llam.push({u,o});return{getResponseCode:()=>cod,getContentText:()=>'{}'}}},MailApp:{sendEmail:(...a)=>mail.push(a)},Session:{getEffectiveUser:()=>({getEmail:()=>'j'})},
  ScriptApp:{getProjectTriggers:()=>trig.slice(),deleteTrigger:t=>trig.splice(trig.indexOf(t),1),newTrigger:f=>({forSpreadsheet:()=>({onEdit:()=>({create:()=>trig.push(f)})}),timeBased:()=>({everyMinutes:()=>({create:()=>trig.push(f)})})})}};
 vm.createContext(cx);vm.runInContext(fs.readFileSync(__dirname+'/Disparador.gs','utf8'),cx);
 const poner=(i,v)=>{const k=ids.indexOf(i);if(k>=0)H['Aprobar semana'].v[7+k][4]=v;H['Ideas'].v.find(f=>f[0]===i)[1]=v};
 const edit=i=>{const k=ids.indexOf(i);return cx.alCambiar({range:k>=0?H['Aprobar semana'].r(8+k,5):H['Ideas'].r(H['Ideas'].v.findIndex(f=>f[0]===i)+1,2)})};
 return{cx,H,C,P,llam,mail,trig,now,poner,edit,cod:c=>cod=c,dormir:f=>alDormir=f,ocupar:h=>C['Estado del proyecto'].v[1][2]=h?'OCUPADO | x | hasta '+h:'LIBRE'};
}
let m=mundo();m.poner('IDEA-W1',G);let r=m.edit('IDEA-W1');ver('Un verde arranca la tarea en menos de un minuto',r==='ARRANCÓ'&&m.llam.length===1&&m.now.t-Date.parse('2026-12-29T18:00:00Z')<6e4);
ver('Llama a la tarea correcta, con la clave en la cabecera y no en el texto',m.llam[0].u.includes('{{tarea_produccion}}/fire')&&m.llam[0].o.headers.Authorization==='Bearer x'&&!m.llam[0].o.payload.includes('Bearer'));
m=mundo();m.poner('IDEA-W1',G);m.dormir(()=>{m.poner('IDEA-W2',G);m.edit('IDEA-W2')});r=m.edit('IDEA-W1');ver('Varios verdes seguidos: un solo arranque',r==='OTRO CAMBIO SIGUE'&&m.llam.length===1);
m=mundo();ver('Dejar en pendiente algo nunca aprobado no arranca nada',m.edit('IDEA-W1')==='SIN VERDE'&&!m.llam.length);
m=mundo();ver('Editar otra columna no arranca nada',m.cx.alCambiar({range:m.H['Aprobar semana'].r(8,3)})==='NADA'&&m.cx.alCambiar({range:m.H['Plan semanal'].r(2,3)})==='NADA');
m=mundo();m.poner('IDEA-SUELTA',G);ver('También funciona desde la pestaña Ideas',m.edit('IDEA-SUELTA')==='ARRANCÓ');
m=mundo();m.poner('IDEA-W1',G);m.ocupar('2026-12-29 15:00');r=m.edit('IDEA-W1');ver('Con una corrida en curso no abre otra',r.startsWith('EN CURSO')&&!m.llam.length&&m.cx.reloj()==='EN CURSO');
m.ocupar();ver('Al liberarse, el reloj la arranca',m.cx.reloj()==='ARRANCÓ'&&m.llam.length===1);
ver('Y no repite enseguida',m.cx.reloj()==='DESCANSO');m.now.t+=11*6e4;m.cx.reloj();m.now.t+=11*6e4;m.cx.reloj();m.now.t+=11*6e4;r=m.cx.reloj();ver('Si no avanza, deja de insistir',r.startsWith('YA SE INTENTÓ')&&m.llam.length===2);
m.H['Plan semanal'].v[1][3]='Lista';ver('Lo ya producido no arranca nada',m.cx.reloj()==='NADA');
m=mundo();m.C['Decisiones'].v.push(['D1','IDEA-W1','Vigente','Aprobación de idea',''],['D2','{{marca_prefijo}}-0003-IG-01','Vigente','Aprobación','{{marca_prefijo}}-0003-IG-01'],['D3','IDEA-W2','Vigente','Aprobación de idea','']);m.C['Calendario'].v.push(['{{marca_prefijo}}-0003-IG-01','REAL','QUEUED','IDEA-W1','v','']);
m.poner('IDEA-W1',R);r=m.edit('IDEA-W1');ver('Quitar el verde anula el permiso al instante, solo de esa idea',m.C['Decisiones'].v[1][2].startsWith('Retirada')&&m.C['Decisiones'].v[2][2].startsWith('Retirada')&&m.C['Decisiones'].v[3][2]==='Vigente'&&r==='ARRANCÓ');
m=mundo();m.C['Calendario'].v.push(['{{marca_prefijo}}-0003-IG-01','REAL','PUBLISHED','IDEA-W1','https://v','https://ig']);m.cx.reloj();let f=m.H['Ideas'].v[1];ver('Avance, video e Instagram se llenan solos',f[3]==='✅ Publicado'&&f[4]==='https://v'&&f[2]==='https://ig');
m=mundo();m.H['Ideas'].v[1][1]=G;r=m.cx.alCambiar({range:m.H['Ideas'].r(2,2)});ver('Marcar en Ideas una idea de la semana cambia también Aprobar semana y arranca',r==='ARRANCÓ'&&m.H['Aprobar semana'].v[7][4]===G&&m.H['Ideas'].fx[2]==="='Aprobar semana'!E8");
m=mundo();m.cod(401);m.poner('IDEA-W1',G);r=m.edit('IDEA-W1');m.now.t+=11*6e4;m.cx.reloj();ver('Clave mala: avisa por correo una vez y no pierde el cambio',r==='ERROR'&&m.mail.length===1&&m.P.POR_REVISAR==='SI'&&!JSON.stringify(m.mail).includes('Bearer'));
m.cod(200);m.now.t+=11*6e4;ver('Cuando la clave vuelve, arranca',m.cx.reloj()==='ARRANCÓ');
m=mundo();m.P.DIA='2026-12-29';m.P.HOY='24';m.poner('IDEA-W1',G);ver('Tope de arranques por día',m.edit('IDEA-W1')==='ERROR'&&!m.llam.length);
m=mundo();m.trig.push('viejo');m.cx.instalar();ver('Instalar deja un solo juego de activadores',JSON.stringify(m.trig)==='["alCambiar","reloj"]');
m=mundo();delete m.P.TOKEN_TAREA;let e='';try{m.cx.instalar()}catch(x){e=x.message}ver('Sin clave no instala',e.includes('TOKEN_TAREA'));
console.log(ok+' de '+n);process.exit(ok===n?0:1);
