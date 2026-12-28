const root=document.documentElement;
function ler(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}}
function gravar(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}}
root.dataset.theme=ler('tema')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
const PLANETAS=['Saturno','Júpiter','Marte','Sol','Vênus','Mercúrio','Lua'];
const DIAS=['Domingo','Segunda-feira','Terça-feira','Quarta-feira','Quinta-feira','Sexta-feira','Sábado'];
const LOCAL={lat:-23.55,lng:-46.63};
function sol(data){
  const r=Math.PI/180,d=new Date(data);d.setHours(12,0,0,0);
  const lw=-LOCAL.lng*r,phi=LOCAL.lat*r,j=d/864e5-.5+2440588-2451545;
  const n=Math.round(j-.0009-lw/(2*Math.PI)),ds=.0009+lw/(2*Math.PI)+n;
  const M=r*(357.5291+.98560028*ds),L=M+r*(1.9148*Math.sin(M)+.02*Math.sin(2*M)+.0003*Math.sin(3*M)+102.9372)+Math.PI;
  const dec=Math.asin(Math.sin(L)*Math.sin(r*23.4397));
  const k=.0053*Math.sin(M)-.0069*Math.sin(2*L),noon=2451545+ds+k;
  const w=Math.acos((Math.sin(-.833*r)-Math.sin(phi)*Math.sin(dec))/(Math.cos(phi)*Math.cos(dec)));
  const set=2451545+.0009+(w+lw)/(2*Math.PI)+n+k;
  const conv=x=>new Date((x+.5-2440588)*864e5);
  return{nascer:conv(2*noon-set),por:conv(set)};
}
// As 24 horas planetárias do "dia planetário" que contém q (do nascer do sol ao nascer seguinte)
function horasDe(q){
  let base=new Date(q),s=sol(base);
  if(q<s.nascer){base.setDate(base.getDate()-1);s=sol(base)}
  const amanha=new Date(base);amanha.setDate(amanha.getDate()+1);
  const primeiro=[3,6,2,5,1,4,0][base.getDay()],lista=[];
  [[s.nascer,s.por,true],[s.por,sol(amanha).nascer,false]].forEach(([ini,fim,dia],t)=>{
    const dur=(fim-ini)/12;
    for(let i=0;i<12;i++)lista.push({planeta:PLANETAS[(primeiro+i+t*12)%7],ini:new Date(+ini+i*dur),fim:new Date(+ini+(i+1)*dur),hora:i+1,dia});
  });
  return{base,lista};
}
function horaPlanetaria(q){
  return horasDe(q).lista.find(h=>q<h.fim)||horasDe(q).lista[23];
}
function lua(q){
  const c=29.530588853,idade=(((q-Date.UTC(2000,0,6,18,14))/864e5)%c+c)%c;
  return['Nova','Crescente','Quarto crescente','Gibosa crescente','Cheia','Gibosa minguante','Quarto minguante','Minguante'][Math.round(idade/c*8)%8];
}
addEventListener('DOMContentLoaded',()=>{
  const b=document.getElementById('tema'),marca=()=>b.setAttribute('aria-checked',root.dataset.theme==='dark');
  b.onclick=()=>{const t=root.dataset.theme==='dark'?'light':'dark';root.dataset.theme=t;gravar('tema',t);marca()};marca();
});
