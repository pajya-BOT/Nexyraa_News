import { useEffect, useState } from "react";

export default function Dashboard(){

  const [tab,setTab]=useState("live");
  const [newsHeatmap,setNewsHeatmap]=useState([]);
  const [liveHeatmap,setLiveHeatmap]=useState([]);
  const [news,setNews]=useState([]);
  const [history,setHistory]=useState({});
  const [loading,setLoading]=useState(true);

  // -------- MARKET TIME --------
  const isMarketOpen=()=>{
    const now=new Date();
    const india=new Date(now.toLocaleString("en-US",{timeZone:"Asia/Kolkata"}));
    const h=india.getHours();
    const m=india.getMinutes();
    const day=india.getDay();

    if(day===0||day===6) return false;
    const mins=h*60+m;
    return mins>=555 && mins<=930;
  };

  // -------- FETCH --------
  const loadNews=async()=>{
    const s=await fetch("http://127.0.0.1:8000/sector-mood");
    const sd=await s.json();

    setNewsHeatmap(
      Object.entries(sd)
        .filter(([n])=>n && n!=="null")
        .map(([n,v])=>({name:n,score:Number(v)}))
    );

    const n=await fetch("http://127.0.0.1:8000/news");
    setNews(await n.json());
  };

  const loadLive=async()=>{
    const s=await fetch("http://127.0.0.1:8000/sector-live");
    const sd=await s.json();

    const formatted=
      Object.entries(sd)
        .filter(([n])=>n && n!=="null")
        .map(([n,v])=>({name:n,score:Number(v)}));

    setLiveHeatmap(formatted);
    setLoading(false);

    // history save
    setHistory(prev=>{
      const copy={...prev};
      formatted.forEach(x=>{
        if(!copy[x.name]) copy[x.name]=[];
        copy[x.name]=[...copy[x.name],x.score].slice(-30);
      });
      return copy;
    });
  };

  // -------- AUTO REFRESH --------
  useEffect(()=>{
    loadNews();
    loadLive();

    const i=setInterval(()=>{
      if(isMarketOpen()) loadLive();
      loadNews();
    },120000);

    return()=>clearInterval(i);
  },[]);

  // -------- PREMIUM COLORS --------
  const bg=(s)=>{
    if(s>0) return "linear-gradient(135deg,#064e3b,#22c55e)";
    if(s<0) return "linear-gradient(135deg,#450a0a,#ef4444)";
    return "#1f2937";
  };

  // -------- MINI TREND CHART --------
  const MiniChart=({name})=>{
    const d=history[name]||[];
    if(d.length<2) return null;

    const max=Math.max(...d);
    const min=Math.min(...d);

    const points=d.map((v,i)=>{
      const x=i*8;
      const y=40-((v-min)/(max-min+0.0001))*40;
      return `${x},${y}`;
    }).join(" ");

    return(
      <svg width="100%" height="40">
        <polyline
          points={points}
          fill="none"
          stroke="#facc15"
          strokeWidth="2"
        />
      </svg>
    );
  };

  // -------- CARDS --------
  const Heatmap=({data})=>(
    <div style={{
      display:"grid",
      gridTemplateColumns:"repeat(auto-fit,minmax(220px,1fr))",
      gap:20,
      marginTop:25
    }}>
      {data.map((x,i)=>(
        <div key={i} style={{
          background:bg(x.score),
          padding:22,
          borderRadius:16,
          boxShadow:"0 8px 25px rgba(0,0,0,0.5)",
          backdropFilter:"blur(8px)"
        }}>
          <h3>{x.name}</h3>

          <p style={{fontSize:22,fontWeight:"bold"}}>
            {x.score>0?"+":""}
            {x.score.toFixed(2)}%
          </p>

          {/* Trend Chart */}
          <MiniChart name={x.name}/>
        </div>
      ))}
    </div>
  );

  const TabBtn=({id,label})=>(
    <button onClick={()=>setTab(id)}
      style={{
        padding:"12px 18px",
        marginRight:10,
        background:tab===id?"#22c55e":"#111827",
        color:"white",
        border:"none",
        borderRadius:10,
        cursor:"pointer",
        fontWeight:"bold"
      }}>
      {label}
    </button>
  );

  // -------- UI --------
  return(
    <div style={{
      background:"linear-gradient(180deg,#020617,#020617,#020617,#020617)",
      minHeight:"100vh",
      padding:30,
      color:"white",
      fontFamily:"Inter"
    }}>

      <h1 style={{fontSize:32}}>
        📊 Nexyraa Market Mood Meter
      </h1>

      <p style={{opacity:0.7}}>
        Market Status:
        {isMarketOpen()?" 🟢 OPEN":" 🔴 CLOSED"}
      </p>

      <div style={{marginTop:20}}>
        <TabBtn id="live" label="📈 LIVE"/>
        <TabBtn id="news" label="📰 NEWS"/>
        <TabBtn id="allnews" label="🗞️ ALL NEWS"/>
      </div>

      {loading && <p>Loading market data...</p>}

      {tab==="live" && !loading &&
        <Heatmap data={liveHeatmap}/>
      }

      {tab==="news" &&
        <Heatmap data={newsHeatmap}/>
      }

      {tab==="allnews" &&
        news.map((n,i)=>(
          <a key={i}
            href={n.url}
            target="_blank"
            rel="noreferrer"
            style={{
              display:"block",
              background:"#111827",
              padding:22,
              borderRadius:14,
              marginTop:16,
              color:"white",
              textDecoration:"none",
              boxShadow:"0 6px 20px rgba(0,0,0,0.5)"
            }}>
            <h3>{n.title}</h3>
            <p style={{opacity:0.6}}>{n.source}</p>
          </a>
        ))
      }

    </div>
  );
}
