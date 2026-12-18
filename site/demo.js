"use strict";
const $ = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const canvas = $("canvas");
const ctx = canvas.getContext("2d", {willReadFrequently: true});
const W = canvas.width, H = canvas.height;
const mint = "#99ffce", ink = "#17173d";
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
function conveyor() {
  const bg = ctx.createLinearGradient(0,0,W,H);
  bg.addColorStop(0,"#25246b");
  bg.addColorStop(1,"#4e40cf");
  rect(0,0,W,H,bg);
  for(let y=12; y<H; y+=24)
    for(let x=12; x<W; x+=24) rect(x,y,2,2,"#ffffff36");
  for (const x of [24, W-24]) for (const y of [24,H-24]) {
    rect(x,y,x>W/2?-24:24,2,"#b3afff");
    rect(x,y,2,y>H/2?-24:24,"#b3afff");
  }
  text("01  /  DISPATCH",45,58,17,"#dfdeff");
  rect(610,39,66,25,"#282563");
  text("CAM 1",618,57,16,"#dfdeff");
  rect(0,262,W,104,ink);
  rect(0,267,W,59,"#7770cd");
  for(let x=Math.round(distance%42)-42;x<W;x+=42){
    polygon("#a6a1ee",[x,267],[x+37,267],[x+4,326],[x-33,326]);
    polygon("#c2bfff",[x,267],[x+4,267],[x-29,326],[x-33,326]);
  }
  rect(0,326,W,7,"#dad8ff");
  rect(0,333,W,27,"#514b99");
  for(let x=12;x<W;x+=42) {
    ctx.beginPath();ctx.arc(x,346,8,0,2*Math.PI);ctx.fillStyle=ink;ctx.fill();
    rect(x-2,344,4,4,"#8f8cc6");
  }
  text("→  →  →",318,403,22,"#bbb9fc");
}
function parcel(x, index) {
  ctx.save();
  ctx.translate(x,0);
  const colors = [["#ffd599","#f69a4a","#b85724"],["#fff5d6","#ffbf60","#d77128"],["#d4cbff","#ada1fe","#7666d6"]];
  const [top,front,side] = colors[index];
  polygon("#18153f55",[-14,310],[154,310],[202,268],[35,268]);
  polygon(top,[0,169],[42,129],[182,129],[140,169]);
  polygon(side,[140,169],[182,129],[182,258],[140,299]);
  rect(0,169,140,130,front);
  polygon("#fffdebab",[55,169],[97,129],[126,129],[84,169]);
  rect(55,169,29,36,"#ffefb3");
  rect(14,220,92,59,"#fffef5");
  text(["A-12","B-04","C-18"][index],24,244,22,ink);
  for(let i=0;i<17;i++)rect(24+i*4,251,1+(i*7)%3,16,ink);
  rect(113,276,18,3,ink);
  text("↑",114,272,21,ink);
  ctx.restore();
}
function bracket(x,y,w,h,label) {
  ctx.strokeStyle=mint;ctx.lineWidth=2;
  ctx.strokeRect(x,y,w,h);
  for(const a of [x,x+w])for(const b of [y,y+h]){
    rect(a-3,b-3,6,6,mint);
  }
  rect(x-1,y-32,88,32,mint);
  text(label,x+9,y-10,20,ink);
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
    const id=((i+1-Math.floor(distance/290))%3+3)%3;
    parcel(x,id);
    if(Math.abs(x-268)<nearest){nearest=Math.abs(x-268);target=x;index=id;}
  }
  if(advance && mode==="Motion")measure();
  const code=["A-12","B-04","C-18"][index];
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
    bracket(target+10,212,100,36,code);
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
  $("#hint").textContent={Vision:"Simulated detection on a sample scene",OCR:"Simulated OCR on a shipping label",Motion:"Live pixels · Blue static / Amber low / Red hot"}[mode];
  draw(false);
});
$("#pause").onclick=()=>{
  paused=!paused;
  $("#pause").textContent=paused?"Play":"Pause";
};
$("#pause").textContent=paused?"Play":"Pause";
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
