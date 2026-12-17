import { useEffect, useMemo, useRef, useState } from "react";

type Interval = "1m" | "3m" | "5m" | "15m" | "30m" | "1h" | "2h" | "4h" | "8h" | "12h" | "1d" | "3d" | "1w" | "1M";
type HlCandle = { t: number; T: number; s: string; i: string; o: string; h: string; l: string; c: string; v: string; n: number };
type Candle = { timestamp: number; open: number; high: number; low: number; close: number; volume: number };

const INFO_URL = "https://api.hyperliquid.xyz/info";
const WS_URL = "wss://api.hyperliquid.xyz/ws";
const INTERVALS: Interval[] = ["1m","3m","5m","15m","30m","1h","2h","4h","8h","12h","1d","3d","1w","1M"];
const INTERVAL_MS: Record<Interval, number> = { "1m":60_000,"3m":180_000,"5m":300_000,"15m":900_000,"30m":1_800_000,"1h":3_600_000,"2h":7_200_000,"4h":14_400_000,"8h":28_800_000,"12h":43_200_000,"1d":86_400_000,"3d":259_200_000,"1w":604_800_000,"1M":2_592_000_000 };

function parseCandle(item: HlCandle): Candle {
  return { timestamp:item.t,open:Number(item.o),high:Number(item.h),low:Number(item.l),close:Number(item.c),volume:Number(item.v) };
}
function validCandle(c: Candle): boolean {
  return [c.timestamp,c.open,c.high,c.low,c.close,c.volume].every(Number.isFinite) && c.low>0 && c.high>=Math.max(c.open,c.close,c.low) && c.low<=Math.min(c.open,c.close);
}
function fmt(value:number):string { return new Intl.NumberFormat("en-US",{minimumFractionDigits:2,maximumFractionDigits:2}).format(value); }
function timeLabel(timestamp:number, interval:Interval):string {
  const date=new Date(timestamp);
  return interval.endsWith("d")||interval==="1w"||interval==="1M" ? date.toLocaleDateString("en-GB",{day:"2-digit",month:"short",year:"2-digit",timeZone:"UTC"}) : date.toISOString().slice(11,16);
}

export function HyperliquidLiveChart() {
  const [interval,setInterval]=useState<Interval>("1m");
  const [candles,setCandles]=useState<Candle[]>([]);
  const [connection,setConnection]=useState<"loading"|"live"|"reconnecting"|"error">("loading");
  const [lastMessageAt,setLastMessageAt]=useState<number|null>(null);
  const [error,setError]=useState("");
  const [now,setNow]=useState(Date.now());
  const [visibleCount,setVisibleCount]=useState(100);
  const [endIndex,setEndIndex]=useState<number|null>(null);
  const [crosshair,setCrosshair]=useState<{x:number;y:number}|null>(null);
  const dragRef=useRef<{x:number;end:number}|null>(null);
  const lastMessageRef=useRef<number|null>(null);
  const chartRef=useRef<SVGSVGElement>(null);

  useEffect(()=>{
    let disposed=false;
    let socket:WebSocket|null=null;
    let reconnectTimer:number|undefined;
    let staleTimer:number|undefined;
    let heartbeatTimer:number|undefined;
    let retry=0;
    let socketOpenedAt:number|null=null;
    let staleCloseRequested=false;
    let current=new Map<number,Candle>();
    lastMessageRef.current=null;
    setLastMessageAt(null);
    setConnection("loading");
    const candleMs=INTERVAL_MS[interval];
    const endTime=Date.now();
    const startTime=endTime-candleMs*500;
    const loadHistory=async()=>{
      const response=await fetch(INFO_URL,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({type:"candleSnapshot",req:{coin:"BTC",interval,startTime,endTime}})});
      if(!response.ok) throw new Error(`Hyperliquid history request failed (${response.status})`);
      const payload=await response.json() as HlCandle[];
      if(!Array.isArray(payload)) throw new Error("Unexpected Hyperliquid candle response");
      const valid=payload.map(parseCandle).filter(validCandle).sort((a,b)=>a.timestamp-b.timestamp);
      current=new Map(valid.map(c=>[c.timestamp,c]));
      if(!disposed){setCandles(valid.slice(-500));setEndIndex(null);}
    };
    const connect=()=>{
      if(disposed)return;
      setConnection(retry===0?"loading":"reconnecting");
      const ws=new WebSocket(WS_URL); socket=ws;
      ws.onopen=()=>{
        socketOpenedAt=Date.now();
        staleCloseRequested=false;
        setError("");
        ws.send(JSON.stringify({method:"subscribe",subscription:{type:"candle",coin:"BTC",interval}}));
      };
      ws.onmessage=(event)=>{
        if(disposed)return;
        try{
          const message=JSON.parse(String(event.data)) as {channel?:string;data?:HlCandle|HlCandle[]};
          if(message.channel!=="candle"||!message.data)return;
          const incoming=Array.isArray(message.data)?message.data:[message.data];
          let accepted=false;
          for(const raw of incoming){const candle=parseCandle(raw);if(validCandle(candle)){current.set(candle.timestamp,candle);accepted=true;}}
          if(!accepted)return;
          const ordered=[...current.values()].sort((a,b)=>a.timestamp-b.timestamp);
          setCandles(ordered.slice(-500));
          const receivedAt=Date.now();lastMessageRef.current=receivedAt;setLastMessageAt(receivedAt);setConnection("live");retry=0;staleCloseRequested=false;
        }catch{setError("Received an unreadable candle update; waiting for the next valid update.");}
      };
      ws.onerror=()=>{if(!disposed)setError("Hyperliquid WebSocket error; reconnecting.");};
      ws.onclose=()=>{
        socketOpenedAt=null;
        staleCloseRequested=false;
        if(disposed)return;
        setConnection("reconnecting");retry+=1;
        reconnectTimer=window.setTimeout(connect,Math.min(1_000*2**Math.min(retry,5),30_000));
      };
    };
    void loadHistory().then(()=>{if(!disposed)connect();}).catch((reason:unknown)=>{
      if(!disposed){setError(reason instanceof Error?reason.message:"Unable to load Hyperliquid candles");setConnection("error");connect();}
    });
    staleTimer=window.setInterval(()=>{
      const lastActivity=Math.max(lastMessageRef.current??0,socketOpenedAt??0);
      if(lastActivity>0&&Date.now()-lastActivity>15_000){
        setConnection("reconnecting");
        if(socket?.readyState===WebSocket.OPEN&&!staleCloseRequested){
          staleCloseRequested=true;
          setError("Hyperliquid candle updates are stale; reconnecting the data feed.");
          socket.close();
        }
      }
    },2_000);
    heartbeatTimer=window.setInterval(()=>setNow(Date.now()),1_000);
    return()=>{
      disposed=true;
      if(reconnectTimer)window.clearTimeout(reconnectTimer);
      if(staleTimer)window.clearInterval(staleTimer);
      if(heartbeatTimer)window.clearInterval(heartbeatTimer);
      if(socket&&socket.readyState<=WebSocket.OPEN){try{socket.send(JSON.stringify({method:"unsubscribe",subscription:{type:"candle",coin:"BTC",interval}}));}catch{/* socket closing */}socket.close();}
    };
  },[interval]);

  const latest=candles[candles.length-1];
  const ageMs=lastMessageAt===null?null:now-lastMessageAt;
  const chart=useMemo(()=>{
    const width=1000,height=390,left=12,right=78,top=18,bottom=34,plotWidth=width-left-right,plotHeight=height-top-bottom;
    const end=Math.min(endIndex??candles.length,candles.length);
    const count=Math.min(visibleCount,end);
    const start=Math.max(0,end-count);
    const visible=candles.slice(start,end);
    const rawMin=visible.length?Math.min(...visible.map(c=>c.low)):0;
    const rawMax=visible.length?Math.max(...visible.map(c=>c.high)):1;
    const padding=Math.max((rawMax-rawMin)*.08,rawMax*.0005);
    const min=rawMin-padding,max=rawMax+padding,range=Math.max(max-min,.01);
    const step=plotWidth/Math.max(count,1);
    const y=(price:number)=>top+(max-price)/range*plotHeight;
    return {width,height,left,right,top,bottom,plotWidth,plotHeight,visible,start,end,count,step,min,max,y};
  },[candles,visibleCount,endIndex]);

  const hoveredIndex=crosshair ? Math.floor((crosshair.x-chart.left)/Math.max(chart.step,1)) : -1;
  const hoveredCandle=hoveredIndex>=0&&hoveredIndex<chart.visible.length?chart.visible[hoveredIndex]:null;

  const pointX=(event:React.PointerEvent<SVGSVGElement>)=>{
    const rect=event.currentTarget.getBoundingClientRect();
    return (event.clientX-rect.left)/rect.width*chart.width;
  };
  const onPointerDown=(event:React.PointerEvent<SVGSVGElement>)=>{
    if(event.button!==0)return;
    event.currentTarget.setPointerCapture(event.pointerId);
    dragRef.current={x:event.clientX,end:chart.end};
  };
  const onPointerMove=(event:React.PointerEvent<SVGSVGElement>)=>{
    const x=pointX(event);
    if(dragRef.current){
      const rect=event.currentTarget.getBoundingClientRect();
      const delta=(event.clientX-dragRef.current.x)/rect.width*chart.width/chart.step;
      setEndIndex(Math.max(1,Math.min(candles.length,Math.round(dragRef.current.end-delta))));
    }
    const rect=event.currentTarget.getBoundingClientRect();
    setCrosshair({x,y:(event.clientY-rect.top)/rect.height*chart.height});
  };
  const onPointerUp=()=>{dragRef.current=null;};
  const onWheel=(event:React.WheelEvent<SVGSVGElement>)=>{
    event.preventDefault();
    const factor=event.deltaY<0?.82:1.22;
    setVisibleCount(current=>Math.max(20,Math.min(300,Math.round(current*factor))));
  };
  const resetView=()=>{setVisibleCount(100);setEndIndex(null);setCrosshair(null);};

  return <section className="chart-frame hl-live-chart" aria-label="Hyperliquid BTC perpetual live chart">
    <div className="chart-heading">
      <div><span className="eyebrow">HYPERLIQUID · BTC PERPETUAL · {interval.toUpperCase()}</span><strong>{latest?fmt(latest.close):"—"}</strong></div>
      <div className="hl-chart-status"><span className={`status-dot ${connection==="live"?"green":connection==="error"?"amber":"muted"}`} />{connection==="live"?"LIVE WEBSOCKET":connection.toUpperCase()}</div>
    </div>
    <div className="hl-chart-controls" role="group" aria-label="Chart interval">
      {INTERVALS.map(value=><button type="button" key={value} aria-pressed={interval===value} className={interval===value?"selected":""} onClick={()=>{setCandles([]);setVisibleCount(100);setEndIndex(null);setCrosshair(null);setInterval(value);}}>{value}</button>)}
      <button type="button" onClick={resetView} title="Reset chart zoom and position">Reset</button>
    </div>
    <div className="hl-chart-meta"><span>Venue: Hyperliquid</span><span>Contract: BTC perpetual</span><span>Drag: pan · Wheel: zoom</span>{hoveredCandle&&<span>O {fmt(hoveredCandle.open)} · H {fmt(hoveredCandle.high)} · L {fmt(hoveredCandle.low)} · C {fmt(hoveredCandle.close)}</span>}</div>
    <svg ref={chartRef} className="btc-chart hl-candles hl-interactive-canvas" viewBox={`0 0 ${chart.width} ${chart.height}`} role="img" aria-label={`Interactive Hyperliquid BTC perpetual ${interval} candlestick chart. Drag to pan and scroll to zoom.`} onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={onPointerUp} onPointerCancel={onPointerUp} onPointerLeave={()=>{if(!dragRef.current)setCrosshair(null);}} onWheel={onWheel}>
      {[0,1,2,3,4].map(n=>{const y=chart.top+n*chart.plotHeight/4;const price=chart.max-n*(chart.max-chart.min)/4;return <g key={n}><line x1={chart.left} x2={chart.width-chart.right} y1={y} y2={y} className="chart-gridline"/><text x={chart.width-chart.right+8} y={y+4} className="hl-axis-label">{fmt(price)}</text></g>;})}
      {chart.visible.map((c,index)=>{
        const x=chart.left+index*chart.step+chart.step/2,rising=c.close>=c.open,top=chart.y(Math.max(c.open,c.close)),bottom=chart.y(Math.min(c.open,c.close));
        return <g key={c.timestamp} className={rising?"candle-up":"candle-down"}><line x1={x} x2={x} y1={chart.y(c.high)} y2={chart.y(c.low)}/><rect x={x-Math.max(chart.step*.34,1)} y={top} width={Math.max(chart.step*.68,1)} height={Math.max(bottom-top,1)} rx=".5"/></g>;
      })}
      {chart.visible.filter((_,i)=>i%Math.max(1,Math.ceil(chart.count/6))===0).map(c=>{const index=chart.visible.indexOf(c),x=chart.left+index*chart.step+chart.step/2;return <text key={c.timestamp} x={x} y={chart.height-8} textAnchor="middle" className="hl-axis-label">{timeLabel(c.timestamp,interval)}</text>;})}
      {crosshair&&<g className="hl-crosshair" pointerEvents="none"><line x1={crosshair.x} x2={crosshair.x} y1={chart.top} y2={chart.height-chart.bottom}/><line x1={chart.left} x2={chart.width-chart.right} y1={crosshair.y} y2={crosshair.y}/></g>}
    </svg>
    <div className="hl-chart-footer"><span>{chart.visible[0]?new Date(chart.visible[0].timestamp).toISOString().replace("T"," ").slice(0,16)+" UTC":"—"}</span><span>{candles.length} candles loaded · {chart.count} visible · scroll to zoom</span><span>{latest?new Date(latest.timestamp).toISOString().replace("T"," ").slice(0,16)+" UTC":"—"}</span></div>
    <div className="hl-chart-diagnostics"><span>Current candle: {latest?new Date(latest.timestamp).toISOString().slice(11,19)+" UTC":"waiting"}</span><span>Last valid socket update: {lastMessageAt?new Date(lastMessageAt).toISOString().slice(11,19)+" UTC": "not received"} · {ageMs===null?"waiting":ageMs<1000?"just now":Math.floor(ageMs/1000)+"s ago"}</span></div>
    {error&&<p className="service-warning" role="status">{error}</p>}
    <p className="hl-chart-disclaimer">Direct public Hyperliquid candle feed for visual comparison. This chart is not yet the backend-validated signal feed; it does not use Binance data.</p>
  </section>;
}
