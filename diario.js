const $=id=>document.getElementById(id);
const CAMPOS=['data','dia','inicio','fim','lua','planeta','como','sono','dormidas','preparo'];
const AUTO=['dia','lua','planeta'];
let manual={};
for(const[id,l]of[['dia',DIAS],['lua',['Nova','Crescente','Quarto crescente','Gibosa crescente','Cheia','Gibosa minguante','Quarto minguante','Minguante']],['planeta',PLANETAS]])l.forEach(v=>$(id).add(new Option(v)));
const local=d=>new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,10);
function automatico(){
  const agora=new Date();
  if(!manual.data)$('data').value=local(agora);
  const hora=$('inicio').value||agora.toTimeString().slice(0,5);
  const q=new Date(($('data').value||local(agora))+'T'+hora);
  const v={dia:DIAS[q.getDay()],lua:lua(q),planeta:horaPlanetaria(q).planeta};
  AUTO.forEach(id=>{if(!manual[id])$(id).value=v[id]});
  $('sonoN').value=$('sono').value;
}
function pratica(p={}){
  const d=document.createElement('div');d.className='pratica';
  d.innerHTML='<input placeholder="Nome da prática" aria-label="Nome da prática"><textarea placeholder="O que fiz e o que percebi" aria-label="Descrição"></textarea><button type="button">Remover</button>';
  d.querySelector('input').value=p.nome||'';d.querySelector('textarea').value=p.texto||'';
  d.querySelector('button').onclick=()=>{if(confirm('Remover esta prática?')){d.remove();rascunho()}};
  $('praticas').append(d);
}
const praticas=()=>[...$('praticas').children].map(d=>({nome:d.querySelector('input').value,texto:d.querySelector('textarea').value}));
function rascunho(){
  const ok=gravar('diario',{v:Object.fromEntries(CAMPOS.map(c=>[c,$(c).value])),manual,praticas:praticas()});
  if(!ok)$('status').textContent='Não consegui salvar o rascunho neste navegador.';
}
function texto(){
  const [a,m,d]=$('data').value.split('-');
  const campos=[['Horário',$('inicio').value+' às '+$('fim').value],['Lua',$('lua').value],['Hora planetária',$('planeta').value],['Como estou',$('como').value],['Sono (1 a 10)',$('sono').value],['Horas dormidas',$('dormidas').value],['Preparatório',$('preparo').value]];
  return [`## ${d}/${m}/${a} · ${$('dia').value}`,...campos.map(([k,v])=>`**${k}:** ${v}`),...praticas().map(p=>`**${p.nome||'Prática'}:** ${p.texto}`)].join('\n\n')+'\n';
}
$('f').addEventListener('input',e=>{
  const id=e.target.id;
  if(id==='url'||id==='chave'){gravar(id,e.target.value);return}
  if(id==='data'||AUTO.includes(id))manual[id]=true;
  automatico();rascunho();
});
$('f').onsubmit=async e=>{
  e.preventDefault();
  if(!$('url').value||!$('chave').value){$('status').textContent='Preencha a conexão com o Google Docs abaixo.';return}
  const b=e.submitter;b.disabled=true;$('status').textContent='Salvando…';
  try{
    const r=await(await fetch($('url').value,{method:'POST',body:JSON.stringify({chave:$('chave').value,texto:texto()})})).json();
    $('status').textContent=r.ok?'Salvo no Docs.':'Não salvou: '+r.erro;
  }catch{$('status').textContent='Sem resposta. Confira no Docs antes de tentar de novo.'}
  b.disabled=false;
};
$('baixar').onclick=()=>{
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([texto()],{type:'text/markdown'}));
  a.download=`diario-${$('data').value}.md`;a.click();
};
$('mais').onclick=()=>{pratica();rascunho()};
function iniciar(r){
  $('f').reset();$('praticas').innerHTML='';manual=r?.manual||{};
  if(r)CAMPOS.forEach(c=>$(c).value=r.v[c]);
  (r?.praticas||[{}]).forEach(pratica);
  $('url').value=ler('url')||'';$('chave').value=ler('chave')||'';
  automatico();
}
$('limpar').onclick=()=>{if(confirm('Limpar o formulário e apagar o rascunho?')){iniciar();rascunho();$('status').textContent='Formulário limpo.'}};
iniciar(ler('diario'));
