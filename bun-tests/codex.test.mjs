import {test,expect} from "bun:test";
import {bits,scalar,signs,crc32,observe,Cache,walk,partition} from "../bun/reference.mjs";
import {workload} from "../bun/workload.mjs";

test("complete native bounded workload",()=>{
  const r=workload();
  expect(Object.fromEntries(Object.entries(r).map(([k,v])=>[k,v.cases]))).toEqual({
    "INV-001":115,"INV-002":1703,"INV-003":13,"INV-004-float":15934,"INV-004-int":792,"INV-005":8404
  });
},120000);
test("scalar finite domain and signed zero",()=>{
  expect(bits(scalar(-1,0,1,1,"candidate"))).toBe("8000000000000000");
  for(const args of [[true,1,1,1],[0,1,1,1],[1,-1,1,1],[1,1,0,1],[1,1,NaN,1],[1,1,1,Infinity]])
    expect(()=>scalar(...args,"candidate")).toThrow();
});
test("CRC and asymmetric trace boundaries",()=>{
  expect(crc32([...new TextEncoder().encode("123456789")])).toBe(0xcbf43926);
  expect(signs([-1,-0,0,Number.MIN_VALUE,-Number.MIN_VALUE])).toEqual([255,1,1,1,255]);
  const t=Array.from({length:20},(_,i)=>[i,-1]);
  expect(observe(t,Array(5).fill(12))[1]).toEqual([81,24]);
  expect(observe(t,Array(5).fill(12),true)[1]).toEqual([20,20]);
  expect(observe(t,Array(5).fill(1),true)[1][0]).toBeGreaterThan(observe(t,Array(5).fill(1))[1][0]);
  expect(()=>observe([[1],[1,2]],[1,1,1,1,1])).toThrow();
});
test("cache isolation, framing, types and invalid warm lookup",()=>{
  const c=new Cache(2),t=[[1,-1],[2,0]],e=[1,2];
  const a=c.evaluate(t,e);a.trace[0][0]="bad";
  expect(c.evaluate(t,e,[]).trace[0][0]).toBe(bits(1));
  c.evaluate(t,e,[[2n],[2n]]);
  c.evaluate(t,e,[[2],[2]]);
  expect([c.hits,c.misses]).toEqual([1,3]);
  expect(()=>c.evaluate(t,[1])).toThrow();
  expect(()=>c.evaluate(t,e,[[2n]])).toThrow();
  expect([c.hits,c.misses]).toEqual([1,3]);
});
test("walk counterexamples and domain",()=>{
  const f=walk(3,0).next().value,r=walk(3,0,"balanced",true).next().value;
  expect(f.flat().every((v,i)=>v===r.flat()[i])).toBe(true);
  expect(f.flat().map(bits)).not.toEqual(r.flat().map(bits));
  expect(()=>walk(4,1).next()).toThrow();
  expect(()=>walk(3,257).next()).toThrow();
});
test("prefix exclusions and bounds",()=>{
  expect(partition(["61787878","62797979","617a7a7a","617a7a7a","71"],1)).toEqual([[[0],[1],[2,3],[4]],11]);
  expect(partition(["",""])).toEqual([[[0,1]],0]);
  expect(()=>partition(["a"],1)).toThrow();
  expect(()=>partition(["aa"],0)).toThrow();
  expect(()=>partition(Array(129).fill("aa"))).toThrow();
});
