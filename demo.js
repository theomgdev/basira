"use strict";
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const canvas = $("canvas");
const ctx = canvas.getContext("2d", {willReadFrequently: true});
const W = canvas.width, H = canvas.height;
const spot = "#ff4a12", ink = "#191916", paper = "#f8f7f2";
let mode = "Vision", paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
let distance = 0, previous, lastTick = 0;
const tile = 24, columns = W / tile;
const heat = new Float32Array(columns * H / tile);

function rect(x, y, w, h, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
}
function polygon(color, ...points) {
  ctx.beginPath();
  points.forEach(([x,y]) => ctx.lineTo(x,y));
  ctx.closePath();
  ctx.fillStyle = color;
  ctx.fill();
}
function text(content, x, y, size, color) {
  ctx.font = "bold " + size + "px Consolas,monospace";
  ctx.fillStyle = color;
  ctx.fillText(content, x, y);
}
function circle(x,y,r,color) {
  ctx.beginPath();
  ctx.arc(x,y,r,0,Math.PI*2);
  ctx.fillStyle=color;
  ctx.fill();
}
function line(x,y,xx,yy,color=ink,width=2) {
  ctx.beginPath();
  ctx.moveTo(x,y);
  ctx.lineTo(xx,yy);
  ctx.strokeStyle=color;
  ctx.lineWidth=width;
  ctx.stroke();
}
function hatch(x,y,w,h,color,space=7) {
  ctx.save();
  ctx.beginPath();
  ctx.rect(x,y,w,h);
  ctx.clip();
  for(let i=0;i<w+h;i+=space) line(x+i,y,x+i-h,y+h,color,1.5);
  ctx.restore();
}

// Keep the warehouse and the rolling stock separate so the sampler only
// measures moving parts. Render the skylights and trusses just once.
const backdrop = document.createElement("canvas");
backdrop.width=W;
backdrop.height=H;
function warehouse() {
  rect(0,0,W,H,"#e7e3d8");
  rect(0,0,W,206,paper);
  circle(553,96,76,spot);
  for(let x=-180;x<W;x+=174) {
    polygon("#dcd8cc",[x,129],[x+164,68],[x+164,172],[x,172]);
    line(x,129,x+164,68,"#9b988f",2);
    hatch(x+79,112,82,40,"#bcb9ae");
  }
  for(const x of [35,56,611]) {
    rect(x,48,10,108,"#b4b0a1");
    rect(x-2,45,14,4,"#8b887c");
  }
  rect(0,143,W,40,"#bab6a9");
  for(let x=10;x<W;x+=21) rect(x,151,17,10,"#e9e6dc");
  for(let x=-18;x<W;x+=96)rect(x,0,4,200,"#99968c");
  for(let y=36;y<178;y+=50)rect(0,y,W,3,"#99968c");
  rect(0,169,W,94,"#d9d5c9");
  rect(0,165,W,5,ink);
  for(let x=-18;x<W;x+=192) {
    rect(x-2,0,9,260,ink);
    rect(x+1,0,2,260,"#a4a194");
    polygon(ink,[x,0],[x+72,0],[x,66]);
    polygon(paper,[x+11,8],[x+52,8],[x+11,45]);
    line(x+6,167,x+78,260,"#8e8a7d",3);
  }
  rect(0,204,W,3,"#a8a69e");
  rect(0,231,W,2,"#a8a69e");
  rect(0,0,W,9,ink);
  rect(16,22,150,33,ink);
  circle(33,38,6,spot);
  text("CAM 01 / A",49,45,18,paper);
  rect(0,262,W,102,ink);
  rect(0,267,W,59,"#a19e94");
  rect(0,326,W,4,paper);
  rect(0,333,W,28,ink);
  for(let x=12;x<W;x+=42) {
    circle(x,346,10,"#b6b2a7");
    circle(x,346,5,ink);
    circle(x,346,2,paper);
  }
  rect(0,364,W,68,paper);
  for(let x=-36;x<W;x+=226) {
    rect(x,364,16,65,ink);
    line(x,363,x+90,431,ink,6);
    hatch(x+20,370,38,13,"#918d82");
  }
  rect(0,H-9,W,9,ink);
  for(let x=305;x<414;x+=40){
    polygon(ink,[x,383],[x+12,383],[x+24,394],[x+12,405],[x,405],[x+12,394]);
  }
  backdrop.getContext("2d").drawImage(canvas,0,0);
}
warehouse();
function conveyor() {
  ctx.drawImage(backdrop,0,0);
  for(let x=Math.round(distance%42)-42;x<W+42;x+=42){
    polygon(ink,[x,267],[x+37,267],[x+4,326],[x-33,326]);
    line(x+3,267,x-30,326,"#ccc8ba",3);
    line(x+8,267,x-25,326,"#9f9a8c",2);
  }
}

const labels = ["A-12","B-04","C-18"];
function parcel(x, index) {
  ctx.save();
  ctx.translate(x,0);
  const [top,front,side] = [["#fff8eb","#f7ebd5","#b3a99a"],["#ff926b",spot,"#bc370d"],["#f4debb","#d8ba8d","#b19670"]][index];
  polygon("#191916bb",[-14,310],[154,310],[202,268],[35,268]);
  polygon(top,[0,169],[42,129],[182,129],[140,169]);
  polygon(side,[140,169],[182,129],[182,258],[140,299]);
  rect(0,169,140,130,front);
  ctx.save();
  ctx.beginPath();
  for(const [px,py] of [[140,169],[182,129],[182,258],[140,299]])ctx.lineTo(px,py);
  ctx.clip();
  hatch(140,129,42,170,ink,6);
  ctx.restore();
  const tape=index===1?paper:spot;
  polygon(tape,[55,169],[97,129],[126,129],[84,169]);
  rect(55,169,29,36,tape);
  line(69,168,110,129,ink,1);
  for(const [a,b,c,d] of [[0,169,42,129],[42,129,182,129],[182,129,182,258],[182,258,140,299],[140,169,182,129]]) line(a,b,c,d);
  ctx.strokeStyle=ink;
  ctx.lineWidth=2;
  ctx.strokeRect(0,169,140,130);
  rect(14,220,92,59,paper);
  ctx.strokeRect(14,220,92,59);
  text(labels[index],24,244,22,ink);
  for(let i=0;i<17;i++)rect(24+i*4,251,1+(i*7)%3,16,ink);
  for(const at of [117,127]){
    rect(at,258,3,14,ink);
    polygon(ink,[at-3,260],[at+1,253],[at+6,260]);
  }
  rect(113,276,21,3,ink);
  ctx.restore();
}
function bracket(x,y,w,h,label) {
  ctx.strokeStyle=ink;ctx.lineWidth=3;
  ctx.strokeRect(x,y,w,h);
  for(const a of [x,x+w])for(const b of [y,y+h]){
    rect(a-6,b-6,12,12,ink);
    rect(a-4,b-4,8,8,paper);
  }
  rect(x-2,y-35,91,35,ink);
  text(label,x+9,y-11,22,paper);
}

// Use the actual rendered pixels before drawing any annotations. Sample every
// fourth pixel and blend the occupied fraction as in the Python MotionMap.
function measure() {
  const pixels=ctx.getImageData(0,0,W,H).data;
  if(previous){
    for(let i=0;i<heat.length;i++){
      const x=i%columns*tile, y=Math.floor(i/columns)*tile;
      let count=0;
      for(let v=y;v<y+tile;v+=4)for(let u=x;u<x+tile;u+=4){
        const p=(v*W+u)*4;
        if(Math.abs(previous[p]-pixels[p])>12 ||
           Math.abs(previous[p+1]-pixels[p+1])>12 ||
           Math.abs(previous[p+2]-pixels[p+2])>12) count++;
      }
      heat[i]+=.2*(Math.min(1,count/9)-heat[i]);
    }
  }
  previous=pixels;
}
function draw(advance) {
  conveyor();
  let nearest=Infinity, target=0, index=0;
  for(let i=-2;i<3;i++){
    const x=Math.round(268+i*290+distance%290);
    if(x < -203 || x > W + 14)continue;
    const id=((i+1-Math.floor(distance/290))%3+3)%3;
    parcel(x,id);
    if(Math.abs(x-268)<nearest){nearest=Math.abs(x-268);target=x;index=id;}
  }
  if(advance && mode==="Motion")measure();
  const code=labels[index];
  let result;
  if(mode==="Motion"){
    let hot=0;
    heat.forEach((v,i)=>{
      if(v>=.35)hot++;
      rect(i%columns*tile,Math.floor(i/columns)*tile,tile-1,tile-1,
           v>=.35?"#ff3458b8":v>=.04?"#ffbe4099":"#3088ff35");
    });
    result=hot+" hot tiles";
  }else if(mode==="OCR"){
    bracket(target+9,215,102,38,code);
    result=code;
  }else{
    bracket(target-12,116,207,196,"box");
    result="box";
  }
  if($("#out").textContent!==result)$("#out").textContent=result;
}
let onScreen = true;
new IntersectionObserver(([entry]) => {onScreen=entry.isIntersecting;}).observe(canvas);
function tick(now) {
  if(onScreen && now-lastTick>=50 && (!paused || (mode==="Motion" && heat.some(v=>v>=.04)))){
    if(!paused)distance+=Math.min(100,now-lastTick)*.075*Number($("#speed").value);
    draw(true);
    lastTick=now;
  }
  requestAnimationFrame(tick);
}
function select(button,group) {
  all(group).forEach(item=>item.setAttribute("aria-pressed",String(button===item)));
}
all("[data-mode]").forEach(button=>button.onclick=()=>{
  if(mode!==button.dataset.mode){previous=null;heat.fill(0);}
  mode=button.dataset.mode;
  select(button,"[data-mode]");
  $("#call").textContent={Vision:'auto.see("box")',OCR:"auto.read().texts()",Motion:'watch.regions("hot")'}[mode];
  $("#hint").textContent={Vision:"Simulated detection. Try OCR to read the label.",OCR:"Simulated OCR. Try the next box.",Motion:"Pixel changes · Blue still / Amber low / Red high"}[mode];
  draw(false);
});
function updatePlayLabel() {
  $("#pause").textContent=paused?"Play":"Pause";
  $("#pause").setAttribute("aria-label",paused?"Play conveyor":"Pause conveyor");
}
$("#step").onclick=()=>{
  paused=true;
  updatePlayLabel();
  distance=(Math.round(distance/290)+1)*290;
  draw(true);
};
$("#pause").onclick=()=>{
  paused=!paused;
  updatePlayLabel();
};
updatePlayLabel();
draw(true);
requestAnimationFrame(tick);

$("#extra").onchange=()=>{
  $("#install").textContent='python -m pip install "basira'+$("#extra").value+' @ git+https://github.com/theomgdev/basira.git"';
};
all("[data-copy]").forEach(button=>button.onclick=async()=>{
  const node=$("#"+button.dataset.copy);
  try {
    await navigator.clipboard.writeText(node.textContent);
    button.textContent="Copied";
  } catch {
    const range=document.createRange();
    range.selectNodeContents(node);
    const selection=getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    button.textContent="Selected";
  }
  setTimeout(()=>button.textContent="Copy",1700);
});

let group="All", expanded=false;
function filter(){
  const query=$("input[type=search]").value.trim().toLowerCase();
  let n=0;
  for(const item of all("#list li")){
    const match=(group==="All"||item.dataset.group===group)&&item.textContent.toLowerCase().includes(query);
    if(match)n++;
    item.hidden=!match||(!expanded&&n>8);
  }
  $("#count").textContent=n ? n+" matching recipe"+(n===1?"":"s") : "No matches. Try a different keyword or category.";
  $("#more").hidden=n<=8;
  $("#more").textContent=expanded?"Show fewer ↑":"Show all "+n+" ↓";
}
all("[data-filter]").forEach(button=>button.onclick=()=>{
  group=button.dataset.filter;
  expanded=false;
  select(button,"[data-filter]");
  filter();
});
$("input[type=search]").oninput=filter;
$("#more").onclick=()=>{expanded=!expanded;filter();};
filter();
