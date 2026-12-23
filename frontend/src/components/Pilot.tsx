"use client";
import dynamic from "next/dynamic";
import {useEffect,useState} from "react";
const MapView=dynamic(()=>import("./SampleMap"),{ssr:false});
type Item={id:string,headline:string,category:string,location:string,source:string,url:string,status:string,latitude:number|null,longitude:number|null,occurred_on:string,published:string,indexed_at:string,received:string,raw_code:string};
type Run={source:string,received:string,error:string,added:number,last_success:string};
const stamp=(s:string)=>s?s.slice(0,16).replace("T"," ")+" UTC":"Unavailable";
const label=(s:string)=>s==="fed"?"Federal Reserve":"GDELT Project";
export default function Pilot(){
 const [data,setData]=useState<{items:Item[],runs:Run[]}>();
 const [error,setError]=useState(false);
 const [filter,setFilter]=useState("All categories"),[query,setQuery]=useState("");
 const [page,setPage]=useState(0),[selected,pick]=useState<Item>();
 useEffect(()=>{
  async function refresh(){
   try{
    const r=await fetch("/api/overview",{signal:AbortSignal.timeout(15000)});
    if(!r.ok) throw Error();
    const body=await r.json();
    setData({items:body.items??[],runs:body.runs??[]});setError(false);
   }catch{setError(true)}
  }
  refresh();const timer=setInterval(refresh,300000);return ()=>clearInterval(timer);
 },[]);
 const items=data?.items??[];
 const matches=items.filter(i=>(filter==="All categories"||filter===i.category)&&
  (i.headline+" "+i.location+" "+label(i.source)).toLowerCase().includes(query.toLowerCase()));
 const pins=matches.filter(i=>i.longitude!=null&&i.latitude!=null);
 const current=selected??matches[0];
 const mono="font-mono uppercase tracking-widest text-xs text-[#aeb6c1]";
 const input="bg-[#11151a] border border-line px-3 py-2 text-sm w-full sm:w-auto";
 return <>
 <header className="flex items-center justify-between pb-5 border-b border-line">
 <strong className="text-xl tracking-[.18em]"><span className="text-signal">◢</span> SIGNAL <span className="text-signal">2</span></strong>
 <span className={mono}>Open sources / Pilot</span></header>
 <h1 className="text-4xl mt-7 mb-2 font-medium tracking-tight">Global activity</h1>
 <p className="text-sm text-[#abb2bb]">Six-hour samples · Up to 40 records per source per run · Latest 240 additions. Reports can overlap and may describe older events.</p>
 {error&&<p role="alert" className="text-orange-300 my-4">Refresh failed. {data?"Showing the last available sample.":"Collection data unavailable."} Retrying in five minutes.</p>}
 {!data&&!error&&<p className="py-8">Retrieving source records…</p>}
 {data&&<>
 <div className="grid lg:grid-cols-[2fr_1fr] my-6 border-y border-line">
 <section style={{background:"radial-gradient(ellipse at center,#162331,#090c10 78%)"}} className="py-4">
 <div className={mono}>{pins.length} mapped / {matches.length} matching records</div>
 <MapView items={pins} pick={pick}/>
 <p className="text-xs text-[#a4adba]">Locations from <a className="underline" href="https://www.gdeltproject.org/">GDELT Project</a> · Select a point to inspect its source.</p>
 </section>
 <aside className="lg:border-l border-line lg:pl-6 py-5">
 <h2 className={mono}>Collection log</h2>
 {["gdelt","fed"].map(s=>{
 const run=data.runs.find(r=>r.source===s);
 return <div key={s} className="py-3 border-b border-line">
 <div className="flex justify-between">{label(s)}<span className="text-signal">{run&&!run.error?"+"+run.added+" new":"Unavailable"}</span></div>
 <small className="text-[#adb4bf]">{run?.error} {run?.last_success&&Date.now()-Date.parse(run.last_success)>7*3600000?"Stale · ":""}Last success {stamp(run?.last_success)}</small></div>})}
 {current&&<div className="mt-6">
 <p className={mono}>{current.status}</p>
 <h2 className="text-xl my-3 leading-snug">{current.headline}</h2>
 <p className="text-sm text-[#adb4bf]">{current.source==="fed"?"Published "+stamp(current.published):"Coded date "+current.occurred_on+" · CAMEO "+current.raw_code+" · Indexed "+stamp(current.indexed_at)}</p>
 <p className="text-sm text-[#adb4bf] mb-3">Collected {stamp(current.received)}</p>
 <a className="text-signal break-all" target="_blank" rel="noopener noreferrer" href={current.url}>{new URL(current.url).hostname} ↗</a></div>}
 </aside></div>
 <div className="flex flex-wrap gap-3 items-center"><h2 className="text-xl mr-auto">Source records</h2>
 <input className={input} aria-label="Search records" placeholder="Search actors or places" value={query} onChange={e=>{setQuery(e.target.value);setPage(0);pick(undefined)}}/>
 <select className={input} value={filter} aria-label="Category" onChange={e=>{setFilter(e.target.value);setPage(0);pick(undefined)}}>
 {["All categories",...Array.from(new Set(items.map(i=>i.category))).sort()].map(c=><option key={c}>{c}</option>)}</select></div>
 {!matches.length&&<p className="p-6">No matching records in this sample.</p>}
 {matches.slice(page*10,page*10+10).map(i=><a href={i.url} target="_blank" rel="noopener noreferrer" key={i.id} className="grid sm:grid-cols-[145px_1fr_150px_20px] gap-2 border-b border-line py-4 items-center hover:bg-[#15191e]">
 <span className={mono}>{i.category}</span><span>{i.headline}</span><span className="text-sm text-[#aeb6c1]">{label(i.source)}</span><span className="text-signal">↗</span></a>)}
 <div className="flex gap-6 justify-end mt-5"><button disabled={!page} className="disabled:opacity-40" onClick={()=>setPage(page-1)}>Previous</button>
 <button disabled={(page+1)*10>=matches.length} className="disabled:opacity-40" onClick={()=>setPage(page+1)}>Next</button></div>
 </>}
 </>
}
