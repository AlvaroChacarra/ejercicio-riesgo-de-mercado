// Revisión de las dos plantillas. Uso: node libros.mjs directorio_plantillas ejecución destino [1|2]
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
import fs from 'node:fs/promises';
import path from 'node:path';
const [base,run,out,only]=process.argv.slice(2);
await fs.mkdir(out,{recursive:true});
const load=async file=>fs.readFile(path.join(run,file),'utf8');
const readRows=async file=>(await load(file)).trim().split(/\r?\n/).slice(1).map(l=>l.split(';'));
const {caso2:ref}=JSON.parse(await load('recalculo.json'));
const navy='#004481',blue='#1464A5',tint='#EAF4FB',ink='#23364A',grey='#465F74',sea='#006452',pale='#DDF3EF';
const euros='#,##0.00;[Red](#,##0.00);0.00', dec='0.000000;(0.000000);0.000000',pct='0.000%;(0.000%);0.000%',dte='dd/mm/yyyy',int='#,##0',pct2='0.00%;(0.00%);0.00%',sci='0.00E+00',covfmt='0.00000000;(0.00000000);0.00000000';
const letter=i=>String.fromCharCode(65+i), col=c=>c.charCodeAt(0)-65;
const rg=(s,a)=>s.getRange(a);
const put=(s,a,v)=>{if(typeof v==='string' && v.startsWith('='))rg(s,a).formulas=[[v]];else rg(s,a).values=[[v]]};
const row=(s,a,vs)=>s.getRange(a).write([vs]);
const num=(s,a,f=euros)=>{const r=rg(s,a);r.setNumberFormat(f);r.format.horizontalAlignment='right'};
const widths=(s,width)=>width.forEach((v,i)=>{rg(s,letter(i)+'1').format.columnWidth=v});
const height=(s,n,h)=>rg(s,'A'+n).format.rowHeight=h;
const lines=(s,x,y,first,last,fn)=>{rg(s,x+first+':'+y+last).formulas=Array.from({length:last-first+1},(_,i)=>fn(i+first))};
const font=(s,a,props)=>{const f=rg(s,a).format.font;for(const [k,v] of Object.entries(props))f[k]=v};
const fill=(s,a,bg)=>{rg(s,a).format.fill=bg};
const input=(s,a,f)=>{num(s,a,f);fill(s,a,'#FFF1C7');font(s,a,{color:'#1149AD',bold:true})};
const linked=(s,a)=>font(s,a,{color:sea});
const total=(s,a)=>{fill(s,a,pale);font(s,a,{bold:true});rg(s,a).format.borders={top:{style:'thin',color:'#87BFB6'}}};
const warn=(s,a,formula)=>rg(s,a).conditionalFormats.addCustom(formula,{fill:'#FBE2DC',font:{color:'#9F2618',bold:true}});
function band(s,n,end,v,start='B'){
 const a=start+n+':'+end+n;
 if(start==='B'&&!['Resultados','PlantillaResultados'].includes(s.name)){fill(s,'A'+n,'#CBDEE9')}
 fill(s,a,navy);font(s,a,{color:'#FFFFFF',bold:true});put(s,start+n,v);height(s,n,19);
}
function heads(s,n,vs,start='B'){
 let a=start+n+':'+letter(col(start)+vs.length-1)+n;
 row(s,start+n,vs);fill(s,a,tint);font(s,a,{bold:true,color:navy});rg(s,a).format.horizontalAlignment='center';height(s,n,18);
}
function note(s,n,value,start='B'){
 put(s,start+n,value);font(s,start+n,{italic:true,color:grey});height(s,n,17);
}
function init(s,title,width,rows,freeze=0,labels=0){
 const end=letter(width.length), all='A2:'+end+rows;
 widths(s,[2.83203125,...width]);s.showGridLines=false;s.tabColor=blue;
 const f=rg(s,all).format;f.font={name:'Arial',size:10,color:'#101820'};f.verticalAlignment='center';f.rowHeight=14;
 put(s,'B2',title);font(s,'B2',{size:14,bold:true,color:navy});height(s,2,24);
 rg(s,'B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#81ACC8'}};
 put(s,'B3','Volver al resumen');font(s,'B3',{bold:true,color:blue});height(s,4,7);
 if(freeze)s.freezePanes.freezeRows(freeze);if(labels)s.freezePanes.freezeColumns(labels);
 return s
}
function result(s,n,width){
 widths(s,width);const a='A1:D'+n;rg(s,a).format.verticalAlignment='center';rg(s,a).format.rowHeight=19;
 font(s,a,{name:'Arial',size:10});s.tabColor=navy;s.showGridLines=false;
}
const names=['','Caso 1 - VaR histórico.xlsx','Caso 2 - Riesgo de mercado.xlsx'];
async function work(i,tabs){
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(base,names[i])));
 const r=w.worksheets.getItem(i===1?'Resultados':'PlantillaResultados');
 const sheets=tabs.map(t=>w.worksheets.add(t));
 w.worksheets.setActiveWorksheet(r.name);
 return [w,r,...sheets];
}
async function finish(w,r,i,ranges){
 console.log('Recalculando',i);w.recalculate();
 console.log((await w.inspect({kind:'table',range:r.name+'!A1:D14',include:'values,formulas',tableMaxRows:14,tableMaxCols:4,maxChars:2200})).ndjson);
 console.log((await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10},maxChars:1300})).ndjson);
 const x=await SpreadsheetFile.exportXlsx(w);await x.save(path.join(out,names[i]));console.log('Exportado',i);
 if(process.env.VISTAS)for(const [name,range] of Object.entries(ranges)){
  const b=await w.render({sheetName:name,range,scale:1.04,format:'png'});
  await fs.writeFile(path.join(process.env.VISTAS,name+'.png'),new Uint8Array(await b.arrayBuffer()));
 }
}
if(!only||only==='1'){
 const [w,r,p,e,q,z]=await work(1,['Posiciones','Escenarios','Cuantiles','Sensibilidad']);
 init(z,'Aportación al VaR y efecto de retirar cada posición',[25,17,17,17,17,17,17],510,22,2);
 init(p,'Valor inicial y flujos del bono',[30,18,18,18,18,20],30);
 init(e,'Escenarios conjuntos y P&G en euros',[11,11,13,13,13,13,13,14,14,14,16,16,16,16,17,17,17],496,8,3);
 init(q,'Del P&G a las diez respuestas',[27,18,18,18,18,18],39);
 band(p,5,'G','01    Posiciones de partida');
 heads(p,6,['Instrumento','Importe','Moneda','Precio local','Unidades','Valor en €']);
 row(p,'B7',['Bono',1e6,'EUR','=F22','=C7/E7','=E7*F7']);
 row(p,'B8',['Efectivo USD',1078300,'USD',1,'=C8/E8','=F8/$C$13']);
 row(p,'B9',['Apple',1078300,'USD','=Series!H2','=C9/E9','=E9*F9/$C$13']);
 row(p,'B10',['Danone',-1e6,'EUR','=Series!I2','=C10/E10','=E10*F10']);
 put(p,'B11','Valor neto en euros');put(p,'G11','=SUM(G7:G10)');
 num(p,'E7:F10',dec);rg(p,'D7:D10').format.horizontalAlignment='center';num(p,'G7:G11');input(p,'C7:C10',euros);linked(p,'E9:E10');total(p,'B11:G11');
 row(p,'B13',['EURUSD (USD por EUR)','=Series!G2','Cupón anual',.03,'Confianza',.95]);
 num(p,'C13',dec);linked(p,'C13');input(p,'E13',pct2);input(p,'G13',pct2);
 band(p,15,'G','02    Descuento anual por vencimiento');
 heads(p,16,['Año de pago','Tipo inicial','Flujo por 1 €','Descuento','Valor por 1 €','Flujo en €']);
 for(let i=0;i<5;i++){
  const n=17+i;row(p,'B'+n,['=ROW()-ROW($B$16)','=Series!'+letter(i+1)+'2','=$E$13'+(i===4?'+1':''),'=1/(1+C'+n+')^B'+n,'=D'+n+'*E'+n,'=D'+n+'*$F$7']);
 }
 put(p,'B22','Precio por euro nominal');put(p,'F22','=SUM(F17:F21)');
 num(p,'C17:C21','0.00000%');linked(p,'C17:C21');num(p,'D17:F22',dec);num(p,'G17:G21');total(p,'B22:G22');
 band(p,24,'G','03    Fuentes y convenciones');
 note(p,25,'Cartera!A2:A5 define las cuatro posiciones. El corto de Danone entra en la cartera con signo negativo.');
 note(p,26,'Series!B2:I2 fija la curva y los precios de hoy. Para convertir USD a EUR dividimos por EURUSD.');
 note(p,27,'Partimos de un valor de mercado de 1.000.000 € para el bono. Su nominal F7 se mantiene fijo.');
 note(p,28,'Enunciado, caso 1, p. 1. Cada par de filas consecutivas de Series representa una sesión.');
 put(p,'B30','=IF(COUNT(C7:C10,E13,G13)=6,"Entradas completas","Falta un importe, el cupón o la confianza")');warn(p,'B30','=COUNT(C7:C10,E13,G13)<>6');
 note(e,5,'Series!A5:I493. Se suman diferencias de tipos en decimal y se aplican cocientes de precios al nivel inicial.');
 note(e,6,'Las columnas L a O recogen el P&G por posición. R mueve solo EURUSD sobre el efectivo y Apple.');
 band(e,7,'K','01    Filas de Series y niveles tras el shock');band(e,7,'R','02    P&G en euros por instrumento y cartera','L');
 heads(e,8,['Desde','Hasta','TCC 1','TCC 2','TCC 3','TCC 4','TCC 5','EURUSD','Apple $','Danone €','Bono','USD','Apple','Danone','Con Danone','Sin Danone','Solo divisa']);
 lines(e,'B','R',9,496,n=>{
  const u=n-4,v=u+1;
  return ['=ROW(Series!B'+u+')','=ROW(Series!B'+v+')',...[...'BCDEF'].map(k=>'=Series!'+k+'$2+(Series!'+k+v+'-Series!'+k+u+')/100'),
  ...[...'GHI'].map(k=>'=Series!'+k+'$2*Series!'+k+v+'/Series!'+k+u),
  '='+[...'DEFGH'].map((k,j)=>'Posiciones!$G$'+(17+j)+'/(1+'+k+n+')^Posiciones!$B$'+(17+j)).join('+')+'-Posiciones!$G$7',
  '=Posiciones!$F$8/I'+n+'-Posiciones!$G$8','=Posiciones!$F$9*J'+n+'/I'+n+'-Posiciones!$G$9','=Posiciones!$F$10*K'+n+'-Posiciones!$G$10',
  '=SUM(L'+n+':O'+n+')','=SUM(L'+n+':N'+n+')','=(Posiciones!$C$8+Posiciones!$C$9)/I'+n+'-SUM(Posiciones!$G$8:$G$9)'];
 });
 num(e,'D9:H496','0.00000%');num(e,'I9:K496',dec);num(e,'L9:R496');linked(e,'B9:O496');linked(e,'R9:R496');fill(e,'P9:P496',tint);font(e,'P9:P496',{bold:true});
 band(q,5,'G','01    Cuantiles exclusivos de la distribución de P&G');
 heads(q,6,['Medida','Con Danone','Sin Danone','Solo FX','Muestra','Valor']);
 const labels=['Factores','VaR (€)','EaR (€)','EaR / VaR','ES estricto (€)','Casos de cola','P&G inferior (€)','P&G superior (€)'];
 labels.forEach((v,i)=>put(q,'B'+(7+i),v));
 ['Escenarios','Cola','Posición','Orden inferior','Orden superior','Peso inferior','Peso superior'].forEach((v,i)=>put(q,'F'+(7+i),v));
 ['=COUNT(Escenarios!P9:P496)','=1-Posiciones!G13','=(G7+1)*G8','=INT(G9)','=G10+1','=1-G13','=G9-G10'].forEach((v,i)=>put(q,'G'+(7+i),v));
 rg(q,'F7:F13').format.horizontalAlignment='center';num(q,'G8',pct2);num(q,'G9','0.0000');num(q,'G12:G13',pct2);
 for(const [x,k] of [['C','P'],['D','Q'],['E','R']]){
  const a='Escenarios!'+k+'9:'+k+'496';
  const fx='IF(OR(Posiciones!C8<>0,Posiciones!C9<>0),COUNT(Series!G2),0)';
  const long='IF(Posiciones!C7<>0,COUNT(Series!B2:F2),0)+'+fx+'+IF(Posiciones!C9<>0,COUNT(Series!H2),0)';
  put(q,x+'7','='+(x==='C'?long+'+IF(Posiciones!C10<>0,COUNT(Series!I2),0)':x==='D'?long:fx));
  put(q,x+'13','=SMALL('+a+',$G$10)');put(q,x+'14','=SMALL('+a+',$G$11)');
  put(q,x+'8','=-SUMPRODUCT('+x+'13:'+x+'14,$G$12:$G$13)');
  put(q,x+'9','=LARGE('+a+',$G$10)*$G$12+LARGE('+a+',$G$11)*$G$13');
  put(q,x+'10','=IFERROR('+x+'9/'+x+'8,"n.a.")');
  put(q,x+'11','=-AVERAGEIF('+a+',"<"&(-'+x+'8))');
  put(q,x+'12','=COUNTIF('+a+',"<"&(-'+x+'8))');
 }
 num(q,'C8:E11');num(q,'C10:E10','0.0000');num(q,'C13:E14');total(q,'B8:E8');
 note(q,15,'Ordenamos el P&G de menor a mayor. El VaR cambia el signo del cuantil. El EaR usa la cola de ganancias.');
 band(q,17,'G','02    Aportación de cada posición en los dos escenarios que delimitan el VaR');
 heads(q,18,['Posición','VaR propio €','Pérdida inf. €','Pérdida sup. €','Aporte €','Sin corto €']);
 for(let i=0;i<4;i++){
  const n=19+i,a='Escenarios!'+letter(11+i)+'$9:'+letter(11+i)+'$496';
  const attr=(k,m)=>'AVERAGEIF(Escenarios!'+k+'$9:'+k+'$496,$'+(k==='P'?'C':'D')+'$'+m+','+a+')';
  row(q,'B'+n,['=Posiciones!B'+(7+i),'=IF(Posiciones!C'+(7+i)+'=0,"n.a.",-SMALL('+a+',$G$10)*$G$12-SMALL('+a+',$G$11)*$G$13)','=-'+attr('P',13),'=-'+attr('P',14),'=D'+n+'*$G$12+E'+n+'*$G$13',i===3?'Excluido':'=-'+attr('Q',13)+'*$G$12-'+attr('Q',14)+'*$G$13']);
 }
 linked(q,'B19:E22');linked(q,'G19:G21');put(q,'B23','Suma de aportes');row(q,'D23',['=SUM(D19:D22)','=SUM(E19:E22)','=SUM(F19:F22)','=SUM(G19:G21)']);
 put(q,'B24','Diferencia con el VaR');row(q,'F24',['=F23-C8','=G23-D8']);num(q,'C19:G24');total(q,'B23:G23');warn(q,'F24:G24','=ABS(F24)>0.005');
 note(q,25,'El VaR propio clasifica los activos. Los aportes usan los pesos G12:G13 y la media de las filas empatadas.');
 band(q,27,'G','03    Extremos por VaR individual y efecto de retirar el corto');
 heads(q,28,['Orden','Activo','Aporte €','VaR propio €']);
 for(const [n,fn,j] of [[29,'MAX',13],[30,'MIN',14]]){
  const pos='MATCH(E'+n+',$C$19:$C$22,0)';
  row(q,'B'+n,[n===29?'Mayor riesgo':'Menor riesgo','=INDEX($B$19:$B$22,'+pos+')','=INDEX($F$19:$F$22,'+pos+')','='+fn+'($C$19:$C$22)']);
 }
 num(q,'D29:E30');row(q,'B32',['Efecto del corto (€)','=C8-D8']);num(q,'C32');
 note(q,33,'La diferencia entre carteras vuelve a ordenar todas las pérdidas. Puede diferir del aporte del corto.');
 heads(q,35,['Bordes del cuantil','Fila inicial','Fila final','P&G total €','Peso','Orden']);
 for(let i=0;i<2;i++){
  const n=36+i;
  row(q,'B'+n,[i?'Superior':'Inferior','=INDEX(Escenarios!B$9:B$496,MATCH(E'+n+',Escenarios!P$9:P$496,0))','=C'+n+'+1','=C'+(13+i),'=G'+(12+i),'=G'+(10+i)]);
 }
 num(q,'E36:E37');num(q,'F36:F37',pct2);note(q,39,'Las filas corresponden a Series. En caso de empate, se muestra la primera coincidencia.');
 // Cada cartera reducida tiene dos escenarios de corte propios.
 band(z,5,'H','01    Efecto de retirar una posición sin reinvertir el importe. Cifras en euros.');
 heads(z,6,['Posición','VaR propio','Aporte','VaR sin activo','Incremental','Pérdida inf.','Pérdida sup.']);
 for (let i=0;i<4;i++){
  const n=7+i,j=19+i,k=letter(2+i),ar=k+'$23:'+k+'$510';
  row(z,'B'+n,['=Cuantiles!B'+j,'=Cuantiles!C'+j,'=Cuantiles!F'+j,
    '=G'+n+'*Cuantiles!$G$12+H'+n+'*Cuantiles!$G$13','=Cuantiles!$C$8-E'+n,
    '=-SMALL('+ar+',Cuantiles!$G$10)','=-SMALL('+ar+',Cuantiles!$G$11)']);
 }
 num(z,'C7:H10');linked(z,'B7:D10');fill(z,'F7:F10',pale);font(z,'F7:F10',{bold:true});
 note(z,11,'D usa los dos días de corte de la cartera completa. E vuelve a ordenar el P&G al retirar cada posición.');
 note(z,12,'F = VaR total menos E. Si F es negativo, retirar ese activo eleva el VaR. Solo los aportes de D suman el VaR.');
 band(z,14,'H','02    Tipo a un año. Mayor subida simulada al aplicar cada regla a los mismos 488 movimientos.');
 heads(z,15,['Regla','Máximo (pb)','Fila inicial','Fila final','Desde','Hasta','Tipo simulado']);
 for(const [j,l] of [[16,'G'],[17,'H']]){
  const ar=l+'23:'+l+'510';
  row(z,'B'+j,[j===16?'Absoluta · base':'Relativa · control','=MAX('+ar+')','=INDEX(B23:B510,MATCH(C'+j+','+ar+',0))','=D'+j+'+1',
   '=INDEX(Series!B$5:B$493,D'+j+'-4)/100','=INDEX(Series!B$5:B$493,E'+j+'-4)/100','=Series!B$2+C'+j+'/10000']);
 }
 num(z,'C16:C17');num(z,'D16:E17',int);num(z,'F16:H17','0.00000%');total(z,'B16:H16');
 note(z,18,'Las filas remiten a Series. Cada máximo puede corresponder a una fecha distinta. Un punto básico equivale a 0,01 %.');
 note(z,19,'Un tipo de partida cercano a cero amplifica el cociente. El VaR histórico aplica la variación absoluta a cada nodo.');
 band(z,21,'H','03    P&G de las carteras reducidas (€) y cambio del tipo a un año (pb)');
 heads(z,22,['Fila inicial de Series','Sin bono','Sin USD','Sin Apple','Sin Danone','Absoluto','Relativo']);
 lines(z,'B','H',23,510,n=>{
  const j=n-14,u=n-18;
  return ['=Escenarios!B'+j,...[...'LMN'].map(x=>'=Escenarios!P'+j+'-Escenarios!'+x+j),'=Escenarios!Q'+j,
    '=(Escenarios!D'+j+'-Series!$B$2)*10000','=Series!$B$2*(Series!B'+(u+1)+'/Series!B'+u+'-1)*10000'];
 });
 num(z,'B23:B510',int);num(z,'C23:H510');linked(z,'B23:H510');
 result(r,23,[36,24,20,30]);
 ['C7','C8','E8','C9','C10','C11','C29','C30'].forEach((a,i)=>put(r,'B'+(i+1),'=Cuantiles!'+a));
 ['D29','D30'].forEach((a,i)=>put(r,'C'+(i+7),'=Cuantiles!'+a));
 ['1) Factores de riesgo','2) VaR total','3) VaR de divisa','4) EaR total','5) Ratio EaR / VaR','6) Expected Shortfall','7) Activo de mayor riesgo','9) Activo de menor riesgo'].forEach((v,i)=>put(r,'A'+(i+1),v));
 num(r,'B2:B4');num(r,'B6');num(r,'C7:C8');rg(r,'B7:B8').format.horizontalAlignment='center';font(r,'B1:B8',{bold:true,color:ink});font(r,'C7:C8',{bold:true,color:ink});
 put(r,'A10','Simulación histórica a una sesión, en euros.');put(r,'C10','Confianza');put(r,'D10','=Posiciones!G13');num(r,'D10',pct2);font(r,'A10',{italic:true,color:grey});
 band(r,12,'D','1    Del mercado a la pérdida de cartera','A');
 note(r,13,'La cartera incluye el corto de Danone. Posiciones deduce el nominal del bono de su valor de mercado.','A');
 note(r,14,'Cuantiles ordena los 488 resultados. Los dos escenarios de corte determinan el VaR y sus aportes.','A');
 band(r,16,'D','2    ¿Por qué el aporte de Danone difiere del efecto de retirarla?','A');
 row(r,'A17',['VaR sin Danone','=Cuantiles!D8','Cambio de VaR','=Cuantiles!C32']);num(r,'B17');num(r,'D17');total(r,'A17:D17');
 row(r,'A18',['Aporte de Danone','=Cuantiles!F22','Reordenación','=B18-D17']);num(r,'B18');num(r,'D18');rg(r,'C18').format.horizontalAlignment='center';
 note(r,19,'Sensibilidad compara los cuatro incrementales y las dos reglas para mover el tipo a un año.','A');
 row(r,'A21',['Suma de aportes − VaR (€)','=Cuantiles!F24']);num(r,'B21');warn(r,'B21','=ABS(B21)>0.005');
 put(r,'C21','Control');put(r,'D21','=IF(ABS(B21)<0.005,"Cuadra","Revisar")');rg(r,'C21:D21').format.horizontalAlignment='center';
 fill(r,'A21:D21',tint);font(r,'D21',{bold:true,color:sea});warn(r,'D21','=D21="Revisar"');
 rg(r,'C17').format.horizontalAlignment='center';rg(r,'D7:D8').format.horizontalAlignment='center';
 await finish(w,r,1,{Resultados:'A1:D21',Posiciones:'A1:G30',Escenarios:'A1:R14',Cuantiles:'A1:G39',Sensibilidad:'A1:H29'});
}

if(!only||only==='2'){
 const [w,r,m,c,k,g,mc,s,t,v,a,f]=await work(2,['Modelo','Cambios','Calibracion','DGV','MonteCarlo','Sorteos','Estres','Ventanas','Adverso','Ejecucion']);
 const orig=w.worksheets.getItem('Datos_ejercicio');
 init(m,'Cartera, valoración de la put y sensibilidades',[31,19,19,22,18,18],38);
 init(c,'Variaciones de mercado en orden cronológico',[17,17,17,17,17,17,17,17,17,17],511,8,2);
 init(k,'Covarianzas del horizonte y factorización de Cholesky',[29,18,18,18,18,18,18],54);
 init(g,'Cuantil del P&G delta-gamma-vega',[25,17,17,17,17,17,17,17,17,17,17,17,17,17,17,17],169,0);
 init(mc,'VaR por revaloración completa de la put',[25,17,16,16,17,17,17],33);
 init(s,'Revaloración de los sorteos que fijan el cuantil',[15,14,12,14,14,14,14,14,14,14,14,14,14,14,14,14,16,16,16,16],28,8,5);
 init(t,'Selección de la ventana de estrés',[32,18,18,18,18,18],28);
 init(v,'Universo de ventanas móviles de 252 sesiones',[17,17,19,19,19,16],4451,8,3);
 init(a,'Escenario adverso y consumo del límite',[27,18,18,18,18,18,18],34);
 init(f,'Parámetros que identifican la simulación',[32,19,19,20,19,19],33);
 band(m,5,'G','01    Enunciado del caso 2 y niveles de Datos_ejercicio!B4:E4');
 heads(m,6,['Instrumento','Unidades','Precio (€)','Valor inicial (€)','Peso','Fecha']);
 row(m,'B7',['BBVA',30000,'=Datos_ejercicio!C4','=C7*D7','=IFERROR(E7/$E$10,"n.a.")','=Datos_ejercicio!B4']);
 row(m,'B8',['Telefónica',50000,'=Datos_ejercicio!D4','=C8*D8','=IFERROR(E8/$E$10,"n.a.")']);
 row(m,'B9',['Put europea sobre BBVA',30000,'=G20','=C9*D9','=IFERROR(E9/$E$10,"n.a.")']);
 row(m,'B10',['Cartera']);row(m,'E10',['=SUM(E7:E9)','=SUM(F7:F9)']);input(m,'C7:C9',int);num(m,'D7:D9',dec);num(m,'E7:E10');num(m,'F7:F10',pct2);num(m,'G7',dte);total(m,'B10:G10');linked(m,'D7:D8');linked(m,'G7');
 row(m,'B12',['Tipo continuo',.03,'Vol. implícita','=Datos_ejercicio!E4','Strike ATM','=D7']);
 row(m,'B13',['Plazo inicial (años)',.5,'Días naturales',10,'Base anual',365]);
 row(m,'B14',['Plazo final (años)','=C13-E13/G13','Sesiones',10,'Confianza',.99]);
 row(m,'B15',['Correlación alternativa',.9,'Cola','=1-G14','Límite (€)',250000]);
 input(m,'C12',pct2);input(m,'C13',dec);num(m,'C14',dec);num(m,'E12',pct);linked(m,'E12');num(m,'G12',dec);input(m,'E13:E14',int);input(m,'G13',int);input(m,'G14',pct2);input(m,'C15','0.00');num(m,'E15',pct2);input(m,'G15',euros);
 band(m,17,'G','02    Black-Scholes con dividendo cero y una acción por contrato');
 note(m,18,'La segunda fila mantiene el spot y la volatilidad de hoy. Solo cambia el plazo.');
 heads(m,19,['Valoración','Años','d1','d2','K descontado','Put (€)']);
 for(const j of [20,21]){
  row(m,'B'+j,[j===20?'Hoy':'Al horizonte','=C'+(j-7),'=(LN($D$7/$G$12)+($C$12+$E$12^2/2)*C'+j+')/($E$12*SQRT(C'+j+'))','=D'+j+'-$E$12*SQRT(C'+j+')','=$G$12*EXP(-$C$12*C'+j+')','=F'+j+'*NORMSDIST(-E'+j+')-$D$7*NORMSDIST(-D'+j+')']);
 }
 num(m,'C20:G21',dec);
 band(m,23,'G','03    Coeficientes del P&G de cartera en euros');
 heads(m,24,['Magnitud','Valor','Unidad']);
 const vals=[['Delta','=NORMSDIST(D20)-1','acciones / put'],['Gamma','=EXP(-(D20^2)/2)/SQRT(2*PI())/(D7*E12*SQRT(C13))','por euro'],['Vega','=D7*EXP(-(D20^2)/2)/SQRT(2*PI())*SQRT(C13)','por 1,00 de vol.'],['Delta neta de BBVA','=C7+C9*C25','acciones'],['Vega por punto porcentual','=C9*C27/100','€ por punto'],['Tiempo, c','=C9*(G21-G20)','€'],['Exposición BBVA, a','=C28*D7','€ por retorno'],['Exposición Telefónica, b','=E8','€ por retorno'],['Exposición a vol., v','=C9*C27','€ por 1,00'],['Convexidad BBVA, g','=C9*C26*D7^2/2','€ por retorno²']];
 vals.forEach((v,i)=>row(m,'B'+(25+i),v));num(m,'C25:C27',dec);num(m,'C28:C34');
 note(m,36,'P&G aproximado = c + a × rBBVA + b × rTEF + v × Δσ + g × rBBVA². Los tres shocks se expresan en decimal.');
 note(m,37,'E13 resta días naturales al plazo de la put. E14 fija las sesiones para escalar la covarianza.');
 // La ventana de la fila 9 arranca en el dato más antiguo. La fila 4451 termina en la fecha de valoración.
 const windows=await readRows('ventanas_estres.csv');
 if(windows.length!==4443)throw Error('Universo incompleto');
 note(v,5,'B y C enlazan con las fechas del histórico. D a F proceden de ventanas_estres.csv, calculado por resolver.py.');
 note(v,6,'D conserva la serie original. Solo como control, F usa la media de los días vecinos el 09/09/2022.');
 band(v,7,'G','2c    VaR al 99 % en euros a diez sesiones. La cartera se mantiene fija.');
 heads(v,8,['Desde','Hasta','DGV con put','Solo acciones','Control de vol.','Fila de inicio']);
 lines(v,'B','C',9,4451,n=>['=Datos_ejercicio!B'+(4706-n),'=Datos_ejercicio!B'+(4455-n)]);
 rg(v,'D9:F4451').values=windows.map(d=>[+d[2],+d[4],+d[6]]);
 lines(v,'G','G',9,4451,n=>['=ROW(Datos_ejercicio!B'+(4706-n)+')']);
 num(v,'B9:C4451',dte);num(v,'D9:F4451');linked(v,'B9:C4451');linked(v,'G9:G4451');font(v,'D9:F4451',{color:'#154B93'});
 fill(v,'D9:D4451',tint);
 band(t,5,'G','2c    Máximos de las series de Ventanas. Desempate por fecha de inicio más antigua.');
 heads(t,6,['Criterio','Índice','Inicio','Fin','VaR (€)','Fila inicial']);
 for(const [j,l] of [[7,'D'],[8,'D'],[9,'E'],[10,'F']]){
  const ar='Ventanas!'+l+'$9:'+l+'$4451';
  row(t,'B'+j,[['Con put','Segunda con put','Solo acciones','Control con vol. imputada'][j-7],'=MATCH(F'+j+','+ar+',0)','=INDEX(Ventanas!B$9:B$4451,C'+j+')','=INDEX(Ventanas!C$9:C$4451,C'+j+')',j===8?'=LARGE('+ar+',2)':'=MAX('+ar+')','=INDEX(Ventanas!G$9:G$4451,C'+j+')']);
 }
 num(t,'D7:E10',dte);num(t,'F7:F10');total(t,'B7:G7');
 row(t,'B12',['Diferencia entre las dos (€)','=F7-F8']);
 row(t,'B13',['Solo acciones en la primera','=INDEX(Ventanas!E9:E4451,C7)']);
 row(t,'B14',['Puesto sin put','=RANK(C13,Ventanas!E9:E4451,0)']);
 row(t,'B15',['N.º de ventanas','=COUNT(Ventanas!D9:D4451)']);
 row(t,'B16',['Vol. original (09/09/22)','=Datos_ejercicio!E942']);
 row(t,'B17',['Control · media vecina','=AVERAGE(Datos_ejercicio!E941,Datos_ejercicio!E943)']);
 num(t,'C12:C13');num(t,'C14:C15',int);num(t,'C16:C17','0.0000%');
 band(t,19,'G','Contraste de la ventana seleccionada con sus 251 cambios');
 row(t,'B20',['VaR recalculado en Excel','=DGV!D16','% del valor inicial','=IFERROR(C20/Modelo!E10,"n.a.")']);
 row(t,'B21',['Excel menos barrido (€)','=C20-F7']);row(t,'B22',['Exceso sobre el reciente','=C20-DGV!C16','Variación','=IFERROR(C22/DGV!C16,"n.a.")']);
 num(t,'C20:C22');num(t,'E20:E22',pct2);total(t,'B20:E20');warn(t,'C21','=ABS(C21)>0.005');
 note(t,24,'F7 conserva todos los datos originales, incluido el 10,464 % del 09/09/2022. F10 es solo un control.');
 note(t,25,'La búsqueda completa se ejecuta en Python. En Excel se elige el máximo y se vuelve a resolver su cuantil.');
 note(t,26,'Si cambia la cartera o el histórico, hay que repetir el barrido. Ejecucion contrasta los datos de partida.');
 note(c,5,'La fuente tiene primero el nivel más reciente. Dividimos el cierre posterior por el anterior y restamos uno.');
 note(c,6,'En volatilidad restamos niveles en decimal. Un cambio de 0,01 equivale a un punto porcentual.');
 band(c,7,'F','2a    504 niveles recientes');band(c,7,'K','2c    252 niveles de la ventana seleccionada','G');
 const hh=['Inicio','Fin','r BBVA','r Telefónica','Δσ'];
 heads(c,8,[...hh,...hh]);
 lines(c,'B','F',9,511,n=>{let i=516-n;return ['=Datos_ejercicio!B'+i,'=Datos_ejercicio!B'+(i-1),...[...'CD'].map(x=>'=IFERROR(Datos_ejercicio!'+x+(i-1)+'/Datos_ejercicio!'+x+i+'-1,"n.a.")'),'=Datos_ejercicio!E'+(i-1)+'-Datos_ejercicio!E'+i]});
 lines(c,'G','K',9,259,n=>{
  const idx=(x,j)=>'INDEX(Datos_ejercicio!'+x+'$4:'+x+'$4697,Estres!$G$7-3-'+j+')';
  return ['='+idx('B',n-9),'='+idx('B',n-8),...[...'CD'].map(x=>'=IFERROR('+idx(x,n-8)+'/'+idx(x,n-9)+'-1,"n.a.")'),'='+idx('E',n-8)+'-'+idx('E',n-9)];
 });
 num(c,'B9:C511',dte);num(c,'D9:F511',pct);num(c,'G9:H259',dte);num(c,'I9:K259',pct);linked(c,'B9:K511');

 const labels=['BBVA','Telefónica','Volatilidad'];
 for(const [p,src,last,tit] of [[5,'DEF',511,'2a    Muestra reciente'],[17,'DEF',511,'2b    Correlación alternativa'],[29,'IJK',259,'2c    Ventana de estrés']]){
  band(k,p,'H',tit);
  heads(k,p+1,['Factor','Cambios','σ diaria','σ horizonte','ρ BBVA','ρ Telefónica','ρ vol.']);
  heads(k,p+6,['Cov. del horizonte',...labels,'L1','L2','L3']);
  for(let i=0;i<3;i++){
   const j=p+2+i,u=p+7+i,ar=x=>'Cambios!'+x+'9:'+x+last;
   row(k,'B'+j,[labels[i],p===17?'=C'+(j-12):'=COUNT('+ar(src[i])+')',p===17?'=D'+(j-12):'=STDEV('+ar(src[i])+')','=D'+j+'*SQRT(Modelo!$E$14)',...[0,1,2].map(h=>p===17?(i+h===1?'=Modelo!$C$15':'='+letter(5+h)+(j-12)):'=CORREL('+ar(src[i])+','+ar(src[h])+')')]);
   row(k,'B'+u,[labels[i],...[0,1,2].map(h=>'=$E'+j+'*$E$'+(p+2+h)+'*'+letter(5+h)+j)]);
   put(k,'F'+u,i?'=C'+u+'/$F$'+(p+7):'=SQRT(C'+u+')');
   if(i)put(k,'G'+u,i===1?'=SQRT(D'+u+'-F'+u+'^2)':'=(D'+u+'-F'+u+'*F'+(u-1)+')/G'+(u-1));
   if(i===2)put(k,'H'+u,'=SQRT(E'+u+'-F'+u+'^2-G'+u+'^2)');
  }
  num(k,'D'+(p+2)+':E'+(p+4),pct);num(k,'F'+(p+2)+':H'+(p+4),dec);num(k,'C'+(p+7)+':H'+(p+9),covfmt);fill(k,'F'+(p+7)+':H'+(p+9),pale);
  const x=p+2;row(k,'B'+(p+10),['Determinante de ρ','=1+2*G'+x+'*H'+x+'*H'+(x+1)+'-G'+x+'^2-H'+x+'^2-H'+(x+1)+'^2']);num(k,'C'+(p+10),dec);warn(k,'C'+(p+10),'=C'+(p+10)+'<=0');
 }
 note(k,16,'Con cambios diarios independientes y covarianza estable, las covarianzas de las sesiones se suman.');
 note(k,28,'En diez sesiones, la desviación típica se multiplica por √10 y las correlaciones se mantienen.');
 note(k,40,'C:E contienen la covarianza del horizonte. F:H contienen su factor de Cholesky L. El VaR se calcula a ese plazo.');
 // Contraste por momentos del polinomio DGV. En DGV, h² es la varianza lineal,
 // α es su proyección sobre la normal BBVA y β multiplica el cuadrado de esa normal.
 band(k,42,'H','2a y 2c    ¿Cuánto cambia el VaR al aproximar el cuantil por Cornish-Fisher?');
 heads(k,43,['P&G a diez sesiones','Reciente','Estrés','Cálculo']);
 const cfLabels=[
  ['Media (€)','Tiempo más el efecto medio de la convexidad.'],
  ['Desviación típica (€)','Incluye la varianza del término cuadrático.'],
  ['Asimetría','Tercer momento central dividido por el cubo de la desviación.'],
  ['Cuantil corregido','Al cuantil normal se suma la corrección por asimetría.'],
  ['VaR Cornish-Fisher (€)','Pérdida al cuantil aproximado.'],
  ['VaR DGV integrado (€)','Cuantil de la misma cartera por integración condicional.'],
  ['Diferencia (€)','Cornish-Fisher menos el VaR integrado.'],
  ['Coste de omitir γ (€)','Primer orden menos Cornish-Fisher, solo como contraste.']
 ];
 cfLabels.forEach(([l,h],i)=>{put(k,'B'+(i+44),l);put(k,'E'+(i+44),h)});
 for(const x of ['C','D']){
  const d='DGV!'+x;
  const eq=['='+d+'11+'+d+'9','=SQRT('+d+'7^2+2*'+d+'9^2)',
   '=(6*'+d+'8^2*'+d+'9+8*'+d+'9^3)/'+x+'45^3',
   '='+d+'12+('+d+'12^2-1)*'+x+'46/6','=-'+x+'44-'+x+'45*'+x+'47',
   '='+d+'16','='+x+'48-'+x+'49','='+d+'13-'+x+'48'];
  eq.forEach((v,i)=>put(k,x+(44+i),v));
 }
 num(k,'C44:D51');num(k,'C46:D47',dec);total(k,'B49:D49');
 note(k,53,'Ambos métodos usan las mismas griegas, el mismo plazo y la misma matriz. Solo cambia el cálculo del cuantil.');
 note(k,54,'La plantilla usa la fila 49. En estrés se comparan los métodos sobre la ventana seleccionada por integración.');
 // El P&G condicionado al shock estandarizado de BBVA es normal. Newton resuelve F(q) = p.
 band(g,5,'H','2a y 2c    Distribución condicional y aproximación lineal');
 heads(g,6,['En euros salvo z','Reciente','Estrés','Cálculo']);
 const dl=['Desv. lineal, h','α lineal','β cuadrático','Desv. residual, s','Tiempo, c','z de la cola','Primer orden (€)','Cuantil inicial','Cuantil final','VaR DGV (€)','Coste de omitir γ','Residuo de la CDF'];
 const hints=['Raíz de la varianza de la parte lineal del P&G.','Covarianza de la parte lineal con el retorno de BBVA, dividida por su desviación.','Coeficiente g por la varianza del retorno de BBVA.','Desviación condicional de la parte no explicada por BBVA.','Cambio de precio de la put al reducir únicamente su vencimiento.','Percentil de la normal estándar.','Se conserva la vega y se elimina el término cuadrático.','La corrección de convexidad solo inicializa el método de Newton.','La última iteración aproxima el percentil inferior del P&G.','Cambiamos el signo del cuantil para expresar una pérdida.','VaR de primer orden menos VaR DGV.','La probabilidad acumulada debe coincidir con la cola objetivo.'];
 dl.forEach((v,i)=>{put(g,'B'+(7+i),v);put(g,'E'+(7+i),hints[i])});
 for(const [x,j,st] of [['C',12,26],['D',36,98]]){
  const co=(i,h)=>'Calibracion!'+letter(2+h)+(j+i),p=i=>'Modelo!$C$'+(31+i);
  const proj=i=>'('+[0,1,2].map(h=>co(i,h)+'*'+p(h)).join('+')+')';
  let vs=['=SQRT('+[0,1,2].map(i=>p(i)+'*'+proj(i)).join('+')+')','='+proj(0)+'/SQRT('+co(0,0)+')','=Modelo!$C$34*'+co(0,0),'=SQRT('+x+'7^2-'+x+'8^2)','=Modelo!$C$30','=NORMSINV(Modelo!$E$15)','=-'+x+'11-'+x+'12*'+x+'7','=-'+x+'13+'+x+'9*(1+('+x+'8/'+x+'7)^2*('+x+'12^2-1))','=O'+(st-3),'=-'+x+'15','='+x+'13-'+x+'16','=O'+(st-2)+'-Modelo!$E$15'];
  vs.forEach((v,i)=>put(g,x+(7+i),v));
  band(g,st-5,'P',x==='C'?'Reciente    Integración del P&G condicional':'Estrés    Integración del P&G condicional');
  heads(g,st-4,['Iteración','Paso','Media',...Array.from({length:6},(_,h)=>['q'+h+' (€)','Densidad '+h]).flat()]);
  put(g,'B'+(st-3),'Cuantil de P&G');put(g,'C'+(st-3),'=16/64');put(g,'B'+(st-2),'Prob. y densidad');put(g,'B'+(st-1),'z BBVA');put(g,'C'+(st-1),'Peso normal');put(g,'D'+(st-1),'P&G medio');
  for(let b=0;b<6;b++){
   let l=letter(4+2*b),r=letter(5+2*b),prev=letter(2+2*b),pd=letter(3+2*b);
   put(g,l+(st-3),b?'='+prev+(st-3)+'-('+prev+(st-2)+'-Modelo!$E$15)/'+pd+(st-2):'='+x+'14');
   for(const a of [l,r]) put(g,a+(st-2),'=SUM('+a+st+':'+a+(st+64)+')');
   put(g,l+(st-1),'Peso × F');put(g,r+(st-1),'Peso × f');
   num(g,l+(st-3));num(g,l+(st-2),'0.000000%');num(g,r+(st-2),sci);
  }
  lines(g,'B','P',st,st+64,n=>['=(ROW()-'+(st+32)+')*$C$'+(st-3),'=EXP(-(B'+n+'^2)/2)/SQRT(2*PI())*$C$'+(st-3),'=$'+x+'$11+$'+x+'$8*B'+n+'+$'+x+'$9*B'+n+'^2',
  ...Array.from({length:6},(_,h)=>['TRUE','FALSE'].map(t=>'=$C'+n+'*NORMDIST('+letter(4+2*h)+'$'+(st-3)+',$D'+n+',$'+x+'$10,'+t+')')).flat()]);
  num(g,'B'+st+':B'+(st+64),'0.00');num(g,'C'+st+':C'+(st+64),sci);num(g,'D'+st+':D'+(st+64));num(g,'E'+st+':P'+(st+64),sci);
  fill(g,'B'+(st-1)+':P'+(st-1),tint);font(g,'B'+(st-1)+':P'+(st-1),{bold:true,color:navy});
 }
 num(g,'C7:D17');num(g,'C12:D12',dec);num(g,'C18:D18',sci);total(g,'B16:D16');warn(g,'C18:D18','=ABS(C18)>0.00000001');
 note(g,19,'Dado z, el P&G tiene media c + αz + βz² y desviación s. Cada par de columnas corrige q con la CDF y su densidad.');
 note(g,164,'La malla de −8 a 8 tiene paso 0,25. Cada nodo aporta su peso normal por la probabilidad condicional.');
 note(g,165,'Newton resta al cuantil anterior la diferencia de probabilidad dividida por la densidad. Se hacen cinco correcciones.');

 // Control de vigencia: no atribuir un cuantil de un juego de escenarios a otra cartera.
 band(f,5,'G','Datos que deben coincidir con la ejecución completa');
 heads(f,6,['Entrada','Libro','Ejecución','Desvío relativo','Procedencia']);
 const pars=[['Acciones BBVA','Modelo!C7',30000],['Acciones Telefónica','Modelo!C8',50000],['Puts','Modelo!C9',30000],['Tipo','Modelo!C12',.03],['Plazo inicial','Modelo!C13',.5],['Días naturales','Modelo!E13',10],['Base de cómputo','Modelo!G13',365],['Sesiones','Modelo!E14',10],['Confianza','Modelo!G14',.99],['Strike','Modelo!G12',ref.spot_bbva],['Volatilidad','Modelo!E12',ref.vol_inicial],['Correlación alternativa','Modelo!C15',.9]];
 pars.forEach(([l,x,y],i)=>{let n=7+i;row(f,'B'+n,[l,'='+x,y,'=ABS(C'+n+'/D'+n+'-1)','Enunciado y modelo'])});
 // Comparar bloques completos de precios con sumas ponderadas sensibles al orden.
 const source=orig.getRange('B4:E4697').values;
 for(const [i,l] of [...'BCDE'].entries()){
  const raw='Datos_ejercicio!'+l+'4:'+l+'4697';
  const refsum=source.reduce((u,b,j)=>u+Number(b[i])*(j+1),0);
  const j=i+19;row(f,'B'+j,[['Fechas','Serie BBVA','Serie Telefónica','Serie de volatilidad'][i],'=SUMPRODUCT('+raw+',Datos_ejercicio!A4:A4697)',refsum,'=ABS(C'+j+'/D'+j+'-1)','Suma ponderada']);
 }
 num(f,'C7:D18',dec);num(f,'C19:D22','#,##0.0000');num(f,'E7:E22',sci);linked(f,'C7:C22');warn(f,'E7:E22','=E7>1E-11');
 row(f,'B24',['Vigencia de los rangos','=IF(AND(MAX(E7:E22)<1E-11,COUNT(Datos_ejercicio!B4:E4697)=18776,COUNT(Modelo!C7:C9)=3),"Vigentes","Recalcular")']);total(f,'B24:C24');warn(f,'C24','=C24<>"Vigentes"');
 note(f,26,'Los rangos de Sorteos y las puntuaciones de Ventanas dependen de la ejecución completa de Python.');
 note(f,27,'Al cambiar un supuesto, se suspende su uso. El límite y el escenario adverso pueden editarse de forma independiente.');
 note(f,28,'Cada suma pondera los niveles por el índice de observación de Datos_ejercicio.');
 note(f,29,'Esta comprobación detecta cambios simples. El modo con originales verifica también las huellas SHA-256.');
 note(f,30,'Fuentes de la columna D. Enunciado, pp. 1 y 2, modelo base de resolver.py y series originales del libro.');
 note(f,31,'Para repetir la selección de rangos y ventanas se usa contrastar.py. El procedimiento figura en la guía de cálculo.');
 const draws=await readRows('sorteos.csv');
 note(s,5,'sorteos.csv aporta los identificadores y normales de cada rango. El orden corresponde al P&G ascendente.');
 note(s,6,'Las columnas I a K multiplican por Cholesky. L a Q revaloran la put. R a U recogen el P&G por posición y su suma.');
 band(s,7,'H','2a y 2b    Selección de la muestra de Python');band(s,7,'Q','Shocks, niveles y Black-Scholes al horizonte','I');band(s,7,'U','P&G en euros','R');
 heads(s,8,['Modelo','Muestra','Rango','ID','Z1','Z2','Z3','r BBVA','r Telefónica','Δσ','BBVA (€)','TEF (€)','Vol. final','d1','d2','Put (€)','BBVA (€)','TEF (€)','Put (€)','Total (€)']);
 rg(s,'B9:H24').values=draws.map(d=>[d[0]==='Rho'?'ρ = 0,90':d[0]==='Estres'?'Estrés':d[0],...d.slice(1).map(Number)]);
 lines(s,'I','U',9,24,n=>{
  const j=n<17?12:n<21?24:36;
  const L=(x,u)=>'Calibracion!$'+x+'$'+(j+u);
  return ['=F'+n+'*'+L('F',0),'=F'+n+'*'+L('F',1)+'+G'+n+'*'+L('G',1),'=F'+n+'*'+L('F',2)+'+G'+n+'*'+L('G',2)+'+H'+n+'*'+L('H',2),
   '=MAX(0,Modelo!$D$7*(1+I'+n+'))','=MAX(0,Modelo!$D$8*(1+J'+n+'))','=IF(Modelo!$E$12+K'+n+'>0,Modelo!$E$12+K'+n+',0.0001)',
   '=IF(L'+n+'>0,(LN(L'+n+'/Modelo!$G$12)+(Modelo!$C$12+N'+n+'^2/2)*Modelo!$C$14)/(N'+n+'*SQRT(Modelo!$C$14)),0)','=O'+n+'-N'+n+'*SQRT(Modelo!$C$14)',
   '=IF(L'+n+'>0,Modelo!$F$21*NORMSDIST(-P'+n+')-L'+n+'*NORMSDIST(-O'+n+'),Modelo!$F$21)',
   '=Modelo!$C$7*(L'+n+'-Modelo!$D$7)','=Modelo!$C$8*(M'+n+'-Modelo!$D$8)','=Modelo!$C$9*(Q'+n+'-Modelo!$D$9)','=SUM(R'+n+':T'+n+')'];
 });
 num(s,'C9:E24',int);num(s,'F9:H24',dec);num(s,'I9:K24',pct);num(s,'L9:Q24',dec);num(s,'N9:N24',pct);num(s,'R9:U24');font(s,'C9:H24',{color:'#154B93'});linked(s,'I9:T24');fill(s,'U9:U24',pale);font(s,'U9:U24',{bold:true});
 for(const j of [10,14,16,18,22])fill(s,'B'+j+':H'+(j+1),tint);
 note(s,26,'Las filas con rangos 19.725 y 20.277 delimitan el intervalo binomial. Los rangos 20.000 y 20.001 fijan el VaR.');
 note(s,27,'Las muestras de 200.000 y 400.000 son prefijos de la simulación base. Los otros modelos reutilizan las mismas normales.');
 band(mc,5,'H','2a    Interpolación exclusiva sobre el P&G de cada muestra');
 heads(mc,6,['Muestra','Escenarios','Posición','Fracción','P&G inf. (€)','P&G sup. (€)','VaR (€)']);
 for(const [i,p] of [13,15,10,18,22].entries()){
  const n=7+i;
  row(mc,'B'+n,[['Base inicial','Base ampliada','Base final','Correlación 0,90','Estrés'][i],'=Sorteos!C'+p,'=(C'+n+'+1)*Modelo!$E$15','=D'+n+'-INT(D'+n+')','=Sorteos!U'+p,'=Sorteos!U'+(p+1),'=IF(AND(Ejecucion!$C$24="Vigentes",INT(D'+n+')=Sorteos!D'+p+',Sorteos!D'+(p+1)+'=INT(D'+n+')+1),-F'+n+'*(1-E'+n+')-G'+n+'*E'+n+',"Recalcular")']);
 }
 num(mc,'C7:C11',int);num(mc,'D7:D11','#,##0.00');num(mc,'E7:E11',pct2);num(mc,'F7:H11');linked(mc,'F7:G11');total(mc,'B9:H9');
 note(mc,13,'Python ordena los dos millones de P&G (PCG64, semilla 42). Excel revalora los sorteos que delimitan el percentil.');
 note(mc,14,'Con 2.000.000 de sorteos el orden es 20.000,01. El peso de la pérdida de rango 20.001 es el 1 %.');
 band(mc,16,'H','Intervalo del 95 % por estadísticos de orden. Solo recoge la incertidumbre de simulación.');
 heads(mc,17,['Modelo','Límite inf. (€)','VaR (€)','Límite sup. (€)','% de cartera','Rango bajo','Rango alto']);
 for(let i=0;i<3;i++){let n=18+i,j=[9,17,21][i];row(mc,'B'+n,[['Base','Correlación 0,90','Estrés'][i],'=IF(Ejecucion!C24="Vigentes",-Sorteos!U'+(j+3)+',"n.a.")','=H'+(i+9),'=IF(Ejecucion!C24="Vigentes",-Sorteos!U'+j+',"n.a.")','=IFERROR(IF(Ejecucion!C24="Vigentes",D'+n+'/Modelo!$E$10,"n.a."),"n.a.")','=Sorteos!D'+j,'=Sorteos!D'+(j+3)])}
 num(mc,'C18:E20');num(mc,'F18:F20',pct2);num(mc,'G18:H20',int);
 band(mc,22,'H','2b    Sensibilidad a la correlación entre las dos acciones');
 row(mc,'B23',['Correlación inicial','=Calibracion!G7','Alternativa','=Modelo!C15']);
 row(mc,'B24',['Incremento de VaR (€)','=IF(Ejecucion!C24="Vigentes",H10-H9,"n.a.")','Relativo','=IFERROR(C24/H9,"n.a.")']);
 num(mc,'C23',dec);num(mc,'E23',dec);num(mc,'C24');num(mc,'E24',pct2);
 note(mc,26,'Se conservan las volatilidades y las dos correlaciones con Δσ. El determinante de la nueva matriz figura en Calibracion!C27.');
 note(mc,27,'Calibracion!F24:H26 transforma los mismos sorteos independientes con la nueva matriz de Cholesky.');
 note(mc,28,'Cada modelo se ordena de nuevo. Por eso los identificadores que rodean el percentil pueden cambiar.');
 row(mc,'B30',['Selección de rangos','=Ejecucion!C24']);warn(mc,'C30','=C30<>"Vigentes"');

 band(a,5,'H','2d    Cambios simultáneos de las acciones y de la volatilidad implícita');
 row(a,'B6',['Retorno BBVA',-.18,'Retorno TEF',-.12,'Δσ',.10]);
 input(a,'C6',pct2);input(a,'E6',pct2);input(a,'G6',pct2);note(a,7,'Enunciado, p. 2. El cambio de volatilidad es aditivo. Se descuenta el plazo de Modelo!E13 días.');
 heads(a,9,['Escenario','BBVA (€)','TEF (€)','Vol. final','d1','d2','Put (€)']);
 for(const j of [10,11,12]){
  row(a,'B'+j,[['Prescrito','Vol. constante','Vol. a la baja'][j-10],'=Modelo!D7*(1+$C$6)','=Modelo!D8*(1+$E$6)','=Modelo!E12'+(j===10?'+$G$6':j===12?'-$G$6':''),'=(LN(C'+j+'/Modelo!G12)+(Modelo!C12+E'+j+'^2/2)*Modelo!C14)/(E'+j+'*SQRT(Modelo!C14))','=F'+j+'-E'+j+'*SQRT(Modelo!C14)','=Modelo!F21*NORMSDIST(-G'+j+')-C'+j+'*NORMSDIST(-F'+j+')']);
 }
 num(a,'C10:H12',dec);num(a,'E10:E12',pct);
 heads(a,14,['P&G en euros','BBVA','Telefónica','Put','Cartera','Sin put','% cubierto']);
 for(let j=15;j<=17;j++)row(a,'B'+j,['=B'+(j-5),'=Modelo!C7*(C'+(j-5)+'-Modelo!D7)','=Modelo!C8*(D'+(j-5)+'-Modelo!D8)','=Modelo!C9*(H'+(j-5)+'-Modelo!D9)','=SUM(C'+j+':E'+j+')','=SUM(C'+j+':D'+j+')','=IFERROR(IF(G'+j+'<0,-E'+j+'/G'+j+',"n.a."),"n.a.")']);
 num(a,'C15:G17');num(a,'H15:H17',pct2);total(a,'B15:H15');
 note(a,19,'La cobertura se mide sobre la pérdida conjunta de las acciones. La alternativa a la baja invierte el cambio de volatilidad.');
 row(a,'B20',['Efecto de subir la vol.','=E15-E16']);num(a,'C20');
 band(a,22,'H','2e    Comparación con el límite de VaR habitual');
 heads(a,23,['Indicador','VaR (€)','Límite (€)','Consumo','Holgura (€)','Decisión']);
 row(a,'B24',['Monte Carlo reciente','=MonteCarlo!H9','=Modelo!G15','=IFERROR(C24/D24,"n.a.")','=IF(Ejecucion!C24="Vigentes",D24-C24,"n.a.")','=IF(Ejecucion!C24<>"Vigentes","Recalcular",IF(F24>=0,"Dentro","Exceso"))']);
 num(a,'C24:D24');num(a,'E24',pct2);num(a,'F24');total(a,'B24:G24');warn(a,'F24:G24','=$G24="Exceso"');
 row(a,'B26',['Pérdida menos VaR (€)','=IF(Ejecucion!C24="Vigentes",-F15-C24,"n.a.")']);num(a,'C26');
 note(a,28,'El límite se aplica al VaR reciente. El escenario es una revaloración hipotética sin probabilidad asignada.');
 note(a,29,'El consumo se mide frente al límite de riesgo. Los porcentajes de la plantilla usan el valor inicial de la cartera.');
 row(a,'B31',['Datos del escenario','=IF(COUNT(C6,E6,G6)=3,"Completos","Incompletos")']);warn(a,'C31','=C31="Incompletos"');
 result(r,30,[4,49,21,26]);
 put(r,'B1','Caso 2    Riesgo de la cartera con put');font(r,'B1',{bold:true,color:navy});
 put(r,'B4','2a    VaR de la ventana reciente');put(r,'C4','VaR (€)');put(r,'D4','% del valor inicial');put(r,'B5','Paramétrico delta-gamma-vega');put(r,'B6','Monte Carlo con revaloración completa');put(r,'B8','Impacto de la aproximación de primer orden');
 put(r,'B10','2c    Ventanas móviles de 252 sesiones');font(r,'B10',{bold:true,color:blue});put(r,'C10','VaR (€)');put(r,'D10','% del valor inicial');
 put(r,'B11','VaR paramétrico estresado');put(r,'B12','Inicio y fin de la ventana seleccionada');
 for(const [j,l] of [[5,'DGV!C16'],[6,'MonteCarlo!H9'],[8,'DGV!C17'],[11,'Estres!C20']]){
  put(r,'C'+j,j===11?'=IF(Ejecucion!C24="Vigentes",Estres!C20,"Recalcular")':'='+l);
  put(r,'D'+j,'=IFERROR(C'+j+'/Modelo!$E$10,"n.a.")');num(r,'C'+j,euros);num(r,'D'+j,pct2);
 }
 for(const x of ['C','D'])put(r,x+'12','=IF(Ejecucion!C24="Vigentes",Estres!'+(x==='C'?'D':'E')+'7,"n.a.")');num(r,'C12:D12',dte);
 heads(r,14,['Otras respuestas','Importe (€)','% cartera o estado']);
 for(const [j,l,y] of [[15,'2b    VaR con correlación 0,90','MonteCarlo!H10'],[16,'2d    P&G del escenario adverso','Adverso!F15'],[17,'2e    Holgura frente al límite','Adverso!F24']]){
   row(r,'B'+j,[l,'='+y,j===17?'=Adverso!G24':'=IFERROR(C'+j+'/Modelo!$E$10,"n.a.")']);num(r,'C'+j);if(j!==17)num(r,'D'+j,pct2);else rg(r,'D17').format.horizontalAlignment='right'
 }
 band(r,19,'D','Comprobación de los resultados');
 row(r,'B20',['Valor inicial de la cartera (€)','=Modelo!E10','=Modelo!G7']);num(r,'C20');num(r,'D20',dte);
 row(r,'B21',['VaR de primer orden (€)','=DGV!C13','Sin gamma']);num(r,'C21');
 row(r,'B22',['Rangos del percentil de Monte Carlo','=Sorteos!D10','=Sorteos!D11']);num(r,'C22:D22',int);
 row(r,'B23',['Consumo del límite','=Adverso!E24','=Adverso!D24']);num(r,'C23',pct2);num(r,'D23','#,##0.00" €"');
 note(r,24,'Impacto en C8 = primer orden (C21) − DGV (C5). D8 lo divide por el valor inicial (C20).');
 row(r,'B25',['Rangos y ventanas de la ejecución','=Ejecucion!C24']);warn(r,'C25','=C25<>"Vigentes"');total(r,'B25:C25');
 note(r,26,'El estrés usa la serie original. Estres!F10 solo mide la sensibilidad al dato del 09/09/2022.');
 for(const area of ['B5:B6','B8','B11:B12']){fill(r,area,'#DEEDF6');font(r,area,{color:navy,bold:true})}
 rg(r,'D15:D17').format.horizontalAlignment='center';rg(r,'D1').format.horizontalAlignment='center';
 note(r,27,'Calibracion compara el cuantil integrado con la aproximación de Cornish-Fisher.');
 put(r,'C1','=Modelo!G14');num(r,'C1','0%" de confianza"');font(r,'C1',{color:navy,bold:true});rg(r,'C1').format.horizontalAlignment='center';
 put(r,'D1','=Modelo!E14');num(r,'D1','0" sesiones"');rg(r,'D1').format.horizontalAlignment='center';
 font(r,'D1',{bold:true,color:navy});rg(r,'D21').format.horizontalAlignment='right';warn(r,'D17','=D17="Exceso"');
 await finish(w,r,2,{PlantillaResultados:'A1:D27',Modelo:'A1:G37',Cambios:'A1:K12',Calibracion:'A1:H54',DGV:'A1:P29',MonteCarlo:'A1:H30',Sorteos:'A1:U27',Estres:'A1:G26',Ventanas:'A1:G13',Adverso:'A1:H31',Ejecucion:'A1:G31'});
}
