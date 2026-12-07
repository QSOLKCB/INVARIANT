// Optional read-only source-fragment comparison. No network or package install.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const expected = '73172ee24c5c703a8e7856546dfdd69681800910';
if (process.argv.length !== 3) throw Error('usage: bun scripts/check_donor.mjs /path/to/pinned/src/quantum.js');
const bytes = readFileSync(process.argv[2]);
const actual = createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
if (actual !== expected) throw Error('donor blob mismatch; use the pinned commit');
const s = bytes.toString('utf8');
const fragment = s.slice(s.indexOf('export function quantumWalk('), s.indexOf('\nfunction envelope(')).replace('export function','function');
// Execute only the hash-pinned and inspected walk body; supply its two helpers.
const donor = new Function('integer','need',fragment+'\nreturn quantumWalk;')(
  (x,a,b)=>Number.isInteger(x)&&x>=a&&x<=b,
  (ok,msg)=>{if(!ok)throw Error(msg);});
let cases=0, components=0, signDiff=0, snapshots=0;
const selected=[0,1,2,3,7,31,64,127,256];
for(const initialCoin of ['balanced','zero']) for(let sites=3;sites<=63;sites+=2){
  let a=new Float64Array(sites), b=new Float64Array(sites);
  a[sites>>1]=initialCoin==='balanced'?Math.SQRT1_2:1;
  const states=[];
  for(let t=0;t<=256;t++){
    const p=t%2?-1:1;
    states.push(Array.from({length:sites},(_,x)=>[
      a[x], initialCoin==='balanced'?-p*b[sites-1-x]:0,
      b[x], initialCoin==='balanced'?p*a[sites-1-x]:0]));
    if(t===256)break;
    const na=new Float64Array(sites), nb=new Float64Array(sites);
    for(let x=0;x<sites;x++){
      na[(x+sites-1)%sites]=(a[x]+b[x])*Math.SQRT1_2;
      nb[(x+1)%sites]=(a[x]-b[x])*Math.SQRT1_2;
    }
    a=na;b=nb;
  }
  for(const steps of selected){
    const d=donor({sites,steps,initialCoin});
    const flat=states[steps].flat();
    for(let i=0;i<flat.length;i++){
      if(flat[i]!==d.amplitudes[i])throw Error('amplitude mismatch');
      components++;
      if(!Object.is(flat[i],d.amplitudes[i]))signDiff++;
    }
    for(const snap of d.snapshots){
      const p=states[snap.step].map(([a,i,b,j])=>a**2+i**2+b**2+j**2);
      if(p.some((x,i)=>!Object.is(x,snap.probabilities[i])))throw Error('probability mismatch');
      snapshots++;
    }
    cases++;
  }
}
console.log(JSON.stringify({cases,components,signDiff,snapshots,sourceBlob:actual,steps:selected},null,2));
