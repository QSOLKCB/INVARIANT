import {bits,scalar,observe,evaluate,Cache,walk,integerWalk,partition} from "./reference.mjs";
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const require=(ok,label)=>{if(!ok)throw new Error(label);};
function* product(values,n) {
  if(!n){yield [];return;}
  for(const x of values)for(const tail of product(values,n-1))yield [x,...tail];
}
const families={};
function family(name,fn){
  const hash=new Bun.CryptoHasher("sha256");let count=0;
  fn(row=>{hash.update(JSON.stringify(row)+"\n");count++;});
  families[name]={cases:count,sha256:hash.digest("hex")};
}
export function workload() {
  family("INV-001",emit=>{
    for(const sign of [-1,1])for(const m of [0,-0,Number.MIN_VALUE,2**-1022,0.1,1,17,Number.MAX_VALUE])
      for(const s of [0,-0,Number.MIN_VALUE,-1,0.25,1,2]){
        const a=bits(scalar(sign,m,1,s,"baseline")),b=bits(scalar(sign,m,1,s,"weighted")),c=bits(scalar(sign,m,1,s,"candidate"));
        require(a===b&&b===c,"scalar parity");emit([a,b,c]);
      }
    for(const rho of [1-2**-53,.85,.7]){
      const a=bits(scalar(1,1,rho,1,"baseline")),b=bits(scalar(1,1,rho,1,"weighted")),c=bits(scalar(1,1,rho,1,"candidate"));
      require(a!==b&&b===c,"near one");emit([a,b,c]);
    }
  });
  family("INV-002",emit=>{
    for(let n=0;n<7;n++){
      const t=Array.from({length:n},(_,i)=>[i%3-1,1-i%2]);
      for(const w of product([1,2,7],5)){
        const a=observe(t,w),b=observe(t,w,true);
        require(same(a[0],b[0])&&same(b[1],[n,n]),"trace parity");emit([a,b]);
      }
    }
    const t=Array.from({length:20},(_,i)=>[i,-1]);
    for(const w of [12,1])emit([observe(t,Array(5).fill(w)),observe(t,Array(5).fill(w),true)]);
  });
  family("INV-003",emit=>{
    const t=[[1,-1],[2,0]],e=[1,2],cache=new Cache(2);
    for(const [tr,en,cv,w] of [[t,e,null,12],[t,e,[],12],[t,e,[[2n],[2n]],12],[t,e,[[2],[2]],12],
       [t,e,[[2n],[2n,2n]],12],[t,e,[[2n,2n],[2n]],12],
       [[[1,-1],[2,-0]],e,null,12],[t,[1,-0],null,12],
       ...[1,2,1,3,2].map(w=>[t,e,null,w])]){
      const a=cache.evaluate(tr,en,cv,w),b=evaluate(tr,en,cv,w);
      require(same(a,b),"cache parity");emit([a,cache.hits,cache.misses]);
      a.trace.length=0;
    }
  });
  family("INV-004-float",emit=>{
    for(const initial of ["balanced","zero"])for(let n=3;n<=63;n+=2){
      const r=walk(n,256,initial,true);
      for(const f of walk(n,256,initial)){
        const g=r.next().value;
        let norm=0;const p=[];
        for(let i=0;i<n;i++){
          let prob=0;
          for(let j=0;j<4;j++){require(f[i][j]===g[i][j],"walk numeric parity");prob+=f[i][j]*f[i][j];}
          p.push(prob);norm+=prob;
        }
        if(initial==="balanced"){
          require(Math.abs(norm-1)<=1e-12,"norm");
          require(p.every((v,i)=>Math.abs(v-p[n-1-i])<=2e-15),"reflection");
        }
        emit([f.map(row=>row.map(bits)),g.map(row=>row.map(bits))]);
      }
      require(r.next().done,"walk length");
    }
  });
  family("INV-004-int",emit=>{
    for(const n of [3,5,9,63])for(const [a,b] of [[1n,1n],[3n,4n],[4n,-3n],[1n,0n],[0n,1n],[-2n,-3n]]){
      let t=0n;
      for(const s of integerWalk(n,32,a,b)){
        let norm=0n;const p=t%2n?-1n:1n;
        for(let i=0;i<n;i++){
          require(s[i][1]===-p*s[n-1-i][2]&&s[i][3]===p*s[n-1-i][0],"integer mirror");
          for(const v of s[i])norm+=v*v;
        }
        require(norm===2n*(a*a+b*b)**t,"integer norm");t++;
        emit(s.map(row=>row.map(String)));
      }
    }
  });
  family("INV-005",emit=>{
    for(let n=0;n<5;n++)for(const items of product(["","61","62","6161","6162","6261","6262"],n))
      for(const block of [1,2,3]){
        const a=partition(items,block,false),b=partition(items,block,true);
        const oracle=items.flatMap((v,i)=>items.indexOf(v)===i?[items.flatMap((x,j)=>x===v?[j]:[])]:[]);
        require(same(a[0],oracle)&&same(b[0],oracle)&&b[1]<=a[1],"partition parity");
        emit([a,b]);
      }
    const items=Array(64).fill("78".repeat(1<<20));
    const a=partition(items,4096,false),b=partition(items,4096,true);
    require(a[1]===126*(1<<20)&&b[1]===64*(1<<20),"duplicate work count");emit([a,b]);
  });
  return families;
}
if(import.meta.main) console.log(JSON.stringify(workload()));
