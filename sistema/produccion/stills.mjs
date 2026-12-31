import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';
import {fileURLToPath} from 'url';import path from 'path';
const R=path.dirname(fileURLToPath(import.meta.url));const [nav,...ts]=process.argv.slice(2);const s=R+'/bundle';
const b=await openBrowser('chrome',nav?{browserExecutable:nav}:{});
const c=await selectComposition({serveUrl:s,id:'Reel',puppeteerInstance:b,logLevel:'error'});
for(const [i,t] of ts.entries()) await renderStill({serveUrl:s,composition:c,frame:Math.min(c.durationInFrames-1,Math.round(t*30)),output:`${R}/salida/fot/${String(i).padStart(3,'0')}.jpeg`,imageFormat:'jpeg',scale:.4,puppeteerInstance:b,logLevel:'error'});
await b.close({silent:true});
