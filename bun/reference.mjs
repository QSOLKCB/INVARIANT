// Native bounded reference lane; JS numbers and explicitly tagged BigInts.
const finite = x => typeof x === "number" && Number.isFinite(x);
const integer = x => Number.isSafeInteger(x);
const fail = () => { throw new RangeError("outside reference domain"); };
export function bits(x) {
  const b = new DataView(new ArrayBuffer(8));
  b.setFloat64(0, x, false);
  return b.getBigUint64(0, false).toString(16).padStart(16, "0");
}
export function scalar(sign, magnitude, rho, scale, mode) {
  if (![1,-1].includes(sign) || ![magnitude,rho,scale].every(finite)
      || magnitude < 0 || rho <= 0 || rho > 1 ||
      !["baseline","weighted","candidate"].includes(mode)) fail();
  return mode === "baseline" || (mode === "candidate" && rho === 1)
    ? scale * sign * magnitude : scale * rho * sign * magnitude;
}
function validateTrace(trace) {
  if (!Array.isArray(trace) || trace.length > 256 ||
      trace.some(row => !Array.isArray(row) || !row.length ||
        row.length > 64 || row.length !== trace[0].length ||
        !row.every(finite))) fail();
}
export function signs(row) { return row.map(v => v < 0 ? 255 : 1); }
const crcTable = Array.from({length:256}, (_,i) => {
  for(let j=0;j<8;j++) i=(i>>>1)^((i&1)?0xedb88320:0);
  return i>>>0;
});
export function crc32(bytes) {
  let crc=0xffffffff;
  for(const b of bytes) crc=(crc>>>8)^crcTable[(crc^b)&255];
  return (crc^0xffffffff)>>>0;
}
const range=(a,b)=>Array.from({length:Math.max(0,b-a)},(_,i)=>a+i);
export function observe(trace, windows, reuse=false) {
  validateTrace(trace);
  if (!Array.isArray(windows) || windows.length!==5 ||
      windows.some(w=>!integer(w)||w<1)||typeof reuse!=="boolean") fail();
  let sc=0,cc=0; const n=trace.length;
  const sign=i=>{sc++;return signs(trace[i]);};
  const crc=s=>{cc++;return crc32(s);};
  const ss=reuse?range(0,n).map(sign):null, cs=reuse?ss.map(crc):null;
  const at=i=>reuse?ss[i]:sign(i), sig=i=>reuse?cs[i]:crc(sign(i));
  const pairs=w=>range(Math.max(1,n-w+1),n).map(i=>[at(i-1),at(i)]);
  const signatures=w=>range(Math.max(0,n-w),n).map(sig);
  const [a,b,c,d,e]=windows;
  return [[pairs(a),signatures(b),n?[at(n-1),range(Math.max(0,n-c-1),n-1).map(at)]:[],
    pairs(d),signatures(e)],[sc,cc]];
}
// Explicit type tags preserve Python's int/float distinction; integers are BigInt.
function keyParts(trace,energy,corrections,window) {
  validateTrace(trace);
  if(!Array.isArray(energy)||energy.length!==trace.length||!energy.every(finite)||
      !integer(window)||window<1) fail();
  const rows=corrections===null?[]:corrections;
  if(!Array.isArray(rows)||(rows.length&&rows.length!==trace.length)) fail();
  const cv=rows.map(row=>{
    if(!Array.isArray(row)||!row.length||row.length>64) fail();
    if(row.every(v=>typeof v==="bigint")) return ["int",row.map(String)];
    if(row.every(finite)) return ["float",row.map(bits)];
    return fail();
  });
  return [trace.map(row=>row.map(bits)),energy.map(bits),cv,window];
}
export function evaluate(trace,energy,corrections=null,window=12) {
  const [t,e,c,w]=keyParts(trace,energy,corrections,window);
  return {trace:t.slice(-w),energy:e.slice(-w),corrections:c.slice(-w),window:w};
}
export class Cache {
  #entries=new Map(); #capacity;
  hits=0; misses=0;
  constructor(capacity=16) {if(!integer(capacity)||capacity<1||capacity>256)fail();this.#capacity=capacity;}
  evaluate(trace,energy,corrections=null,window=12) {
    const k=JSON.stringify(keyParts(trace,energy,corrections,window));
    if(this.#entries.has(k)){
      const v=this.#entries.get(k);this.#entries.delete(k);this.#entries.set(k,v);
      this.hits++;return structuredClone(v);
    }
    const v=evaluate(trace,energy,corrections,window);
    this.#entries.set(k,structuredClone(v));this.misses++;
    if(this.#entries.size>this.#capacity)this.#entries.delete(this.#entries.keys().next().value);
    return v;
  }
}
function walkDomain(n,t,initial) {
  if(!integer(n)||n<3||n>63||n%2!==1||!integer(t)||t<0||t>256||
      !["balanced","zero"].includes(initial))fail();
}
const H=Math.sqrt(0.5);
export function* walk(n,t,initial="balanced",reduced=false) {
  walkDomain(n,t,initial);
  if(typeof reduced!=="boolean")fail();
  if(!reduced){
    let s=Array.from({length:n},()=>[0,0,0,0]);
    s[n>>1]=initial==="balanced"?[H,0,0,H]:[1,0,0,0];
    yield s;
    for(let k=0;k<t;k++){
      s=s.map((_,i)=>{const r=s[(i+1)%n],l=s[(i+n-1)%n];
        return [(r[0]+r[2])*H,(r[1]+r[3])*H,(l[0]-l[2])*H,(l[1]-l[3])*H];});
      yield s;
    }
  }else{
    let a=Array(n).fill(0),b=Array(n).fill(0);
    a[n>>1]=initial==="balanced"?H:1;
    for(let k=0;k<=t;k++){
      const p=k%2?-1:1;
      yield a.map((v,i)=>initial==="zero"?[v,0,b[i],0]:
        [v,-p*b[n-1-i],b[i],p*a[n-1-i]]);
      if(k===t)break;
      const na=Array(n),nb=Array(n);
      for(let i=0;i<n;i++){na[(i+n-1)%n]=(a[i]+b[i])*H;nb[(i+1)%n]=(a[i]-b[i])*H;}
      a=na;b=nb;
    }
  }
}
export function* integerWalk(n,t,a,b) {
  walkDomain(n,t,"balanced");
  if(typeof a!=="bigint"||typeof b!=="bigint"||(a===0n&&b===0n))fail();
  let s=Array.from({length:n},()=>[0n,0n,0n,0n]);s[n>>1]=[1n,0n,0n,1n];yield s;
  for(let k=0;k<t;k++){
    const next=Array.from({length:n},()=>[0n,0n,0n,0n]);
    for(let i=0;i<n;i++)for(let j=0;j<2;j++){
      next[(i+n-1)%n][j]=a*s[i][j]+b*s[i][j+2];
      next[(i+1)%n][j+2]=b*s[i][j]-a*s[i][j+2];
    }
    s=next;yield s;
  }
}
// Canonical hex strings are immutable byte snapshots. Exact substring equality,
// not a probabilistic hash, determines membership. Count bytes, not hex chars.
export function partition(items,block=4096,refine=true) {
  if(!Array.isArray(items)||items.length>128||!integer(block)||block<1||block>65536||
      typeof refine!=="boolean"||items.some(x=>typeof x!=="string"||
      x.length>2097152||x.length%2!==0||/[^0-9a-f]/.test(x)))fail();
  const cohorts=new Map(),groups=[];let reads=0;
  for(let i=0;i<items.length;i++){
    const k=items[i].length;if(!cohorts.has(k))cohorts.set(k,[]);cohorts.get(k).push(i);
  }
  for(const [length,cohort] of cohorts){
    if(!refine){
      const classes=[];
      for(const i of cohort){
        let match=null;
        for(const group of classes){
          let equal=true;
          for(let p=0;p<length;p+=2*block){
            const a=items[i].slice(p,p+2*block),b=items[group[0]].slice(p,p+2*block);
            reads+=(a.length+b.length)/2;if(a!==b){equal=false;break;}
          }
          if(equal){match=group;break;}
        }
        if(match)match.push(i);else classes.push([i]);
      }
      groups.push(...classes);continue;
    }
    let active=[cohort];
    for(let p=0;p<length&&active.length;p+=2*block){
      const next=[];
      for(const group of active){
        if(group.length===1){groups.push(group);continue;}
        const parts=new Map();
        for(const i of group){
          const key=items[i].slice(p,p+2*block);reads+=key.length/2;
          if(!parts.has(key))parts.set(key,[]);parts.get(key).push(i);
        }
        next.push(...parts.values());
      }
      active=next;
    }
    groups.push(...active);
  }
  return [groups.sort((a,b)=>a[0]-b[0]),reads];
}
