(function(root){"use strict";
function esc(s){return String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
const titles=["APRESENTAÇÃO","JUSTIFICATIVA","OBJETIVOS","REFERENCIAL TEÓRICO","PERCURSO METODOLÓGICO","REFERÊNCIAS"];
function extract(draft){
  if(typeof draft!=="string"||draft.trim().length<100)throw Error("Texto da proposta indisponível.");
  const lines=draft.replace(/\r\n?/g,"\n").split("\n"),candidates=lines.map((v,i)=>/^1\.\s+APRESENTA[CÇ][AÃ]O\s*$/i.test(v.trim())?i:-1).filter(i=>i>=0),start=candidates.length?candidates[candidates.length-1]:-1;
  if(start<0)throw Error("Não foi encontrada a seção 1. APRESENTAÇÃO no rascunho.");
  const preamble=lines.slice(0,start),body=lines.slice(start);
  const sections=[];let section=null;
  for(const line of body){
    const t=line.trim();
    const head=t.match(/^([1-6])\.\s+(APRESENTA[CÇ][AÃ]O|JUSTIFICATIVA|OBJETIVOS|REFERENCIAL TE[OÓ]RICO|PERCURSO METODOL[OÓ]GICO|REFER[EÊ]NCIAS)\s*$/i);
    if(head){section={num:Number(head[1]),heading:t,paragraphs:[]};sections.push(section)}
    else if(section&&t)section.paragraphs.push(t);
  }
  if(sections.length!==6||sections.some((s,i)=>s.num!==i+1))throw Error("As seis seções do Anexo VII não foram identificadas na ordem exigida.");
  const period=(preamble.join(" ").match(/(?:Janeiro|Fevereiro|Março|Abril|Maio|Junho|Julho|Agosto|Setembro|Outubro|Novembro|Dezembro)\s+(?:de\s+)?20\d{2}/i)||[])[0]||"Dezembro de 2026";
  return{sections,period};
}
function block(s,num){
  const references=num===6;
  let html='<section class="hz-section" id="hz-section-'+num+'"><h2>'+esc(s.heading)+'</h2>';
  for(const line of s.paragraphs){
    let type="para";
    if(references)type="reference";
    else if(/^3\.[12]\s+/.test(line))type="subheading";
    else if(/^[a-e]\)\s+/.test(line))type="objective";
    html+='<'+(type==="subheading"?"h3":"p")+' class="hz-'+type+'">'+esc(line)+'</'+(type==="subheading"?"h3":"p")+'>';
  }
  return html+"</section>";
}
function build(draft,profile){
  const x=extract(draft), title=String(profile&&profile.topic||"MULHERES NA POLÍTICA EM PATOS-PB: PARTICIPAÇÃO, PERMANÊNCIA E IGUALDADE DE GÊNERO").toUpperCase(),line=String(profile&&profile.line||"Linha 3 — Territórios, Direitos Humanos e Diversidades Socioculturais"),advisor=String(profile&&profile.advisor||"Glória de Lourdes Freire Rabay");
  if(profile&&profile.name&&draft.toLowerCase().includes(String(profile.name).toLowerCase()))throw Error("Nome de candidata encontrado: confira a anonimização.");
  return '<div class="hz-cover hz-front"><div class="hz-cover-top"><p>UNIVERSIDADE FEDERAL DA PARAÍBA</p><p>PROGRAMA DE PÓS-GRADUAÇÃO EM DIREITOS HUMANOS, CIDADANIA E POLÍTICAS PÚBLICAS</p></div><h1>'+esc(title)+'</h1><div class="hz-cover-bottom">João Pessoa-PB<br>'+esc(x.period)+'</div></div>'+
  '<div class="hz-titlepage hz-front"><h1>'+esc(title)+'</h1><div class="hz-presented">Proposta de pesquisa apresentada à Comissão de Seleção do Programa de Pós-Graduação em Direitos Humanos, Cidadania e Políticas Públicas da Universidade Federal da Paraíba — UFPB.<p><strong>Linha de Pesquisa:</strong> '+esc(line)+'</p><p><strong>Sugestão de Orientador(a):</strong> '+esc(advisor)+'</p></div><div class="hz-cover-bottom">João Pessoa-PB<br>'+esc(x.period)+'</div></div>'+
  '<div class="hz-toc hz-front"><h2>SUMÁRIO</h2>'+x.sections.map(s=>'<p>'+esc(s.num+". "+titles[s.num-1])+'</p>').join("")+'</div>'+
  '<div class="hz-document">'+x.sections.map(s=>block(s,s.num)).join("")+'</div>';
}
root.HZ_PRINT={build,extract};
})(window);