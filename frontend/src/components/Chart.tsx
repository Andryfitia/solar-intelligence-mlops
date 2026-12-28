import {useState,useId} from 'react';
import type {Hour} from '../types';
const clock=(h:number)=>String(h).padStart(2,'0')+':00';
export default function Chart({rows,mode}:{rows:Hour[];mode:'energy'|'battery'}){
 const [hover,setHover]=useState<number|null>(null);const id=useId();
 const W=760,H=250,L=42,R=18,T=16,B=30;
 const max=mode==='battery'?100:Math.max(.5,Math.ceil(Math.max(...rows.flatMap(r=>[r.pv_kwh,r.demand_kwh]))*2)/2);
 const x=(i:number)=>L+i*(W-L-R)/23;const y=(v:number)=>T+(1-v/max)*(H-T-B);
 const a=rows.map(r=>mode==='battery'?r.battery_pct:r.pv_kwh);const b=rows.map(r=>r.demand_kwh);
 const line=(values:number[])=>values.map((v,i)=>`${i?'L':'M'} ${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(' ');
 return <div><svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={mode==='battery'?'Hourly battery state of charge':'Hourly solar production and electricity demand'} onPointerMove={e=>{const rect=e.currentTarget.getBoundingClientRect();setHover(Math.max(0,Math.min(23,Math.round(((e.clientX-rect.left)*W/rect.width-L)*23/(W-L-R)))));}} onPointerLeave={()=>setHover(null)}>
 <defs><linearGradient id={id} x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="var(--solar)" stopOpacity=".25"/><stop offset="100%" stopColor="var(--solar)" stopOpacity=".025"/></linearGradient></defs>
 {[0,.25,.5,.75,1].map(p=><g key={p}><line x1={L} y1={y(p*max)} x2={W-R} y2={y(p*max)} stroke="var(--border)" strokeDasharray={p===0?'':'4 5'}/><text x={L-8} y={y(p*max)+4} textAnchor="end" className="chart-label">{mode==='battery'?Math.round(p*max)+'%':(p*max).toFixed(1)}</text></g>)}
 {rows.filter(r=>r.hour%4===0).map(r=><text key={r.hour} x={x(r.hour)} y={H-8} textAnchor="middle" className="chart-label">{clock(r.hour)}</text>)}
 <path d={`${line(a)} L ${x(23)} ${y(0)} L ${x(0)} ${y(0)} Z`} fill={`url(#${id})`}/><path d={line(a)} fill="none" stroke="var(--solar)" strokeWidth="2.8" strokeLinejoin="round" strokeLinecap="round"/>
 {mode==='energy'&&<path d={line(b)} fill="none" stroke="var(--demand)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>}
 {mode==='energy'&&rows.map((r,i)=>r.unmet_kwh>.001?<rect key={i} x={x(i)-4} y={y(r.unmet_kwh)} width="8" height={Math.max(2,y(0)-y(r.unmet_kwh))} rx="2" fill="var(--warn)" opacity=".58"/>:null)}
 {hover!==null&&<g><line x1={x(hover)} y1={T} x2={x(hover)} y2={y(0)} stroke="var(--muted)" strokeDasharray="4 4"/><circle cx={x(hover)} cy={y(a[hover])} r="4.5" fill="var(--solar)" stroke="var(--panel)" strokeWidth="2"/>{mode==='energy'&&<circle cx={x(hover)} cy={y(b[hover])} r="4.5" fill="var(--demand)" stroke="var(--panel)" strokeWidth="2"/>}</g>}
 </svg><div className="chart-inspect">{hover===null?'Hover over the chart to inspect an hour':mode==='battery'?clock(hover)+' / '+a[hover].toFixed(1)+'% battery':clock(hover)+' / Solar '+a[hover].toFixed(2)+' kWh / Demand '+b[hover].toFixed(2)+' kWh / Unserved '+rows[hover].unmet_kwh.toFixed(2)+' kWh'}</div></div>
}