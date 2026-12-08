# Al Fahidi Fort Builder: Streamlit app
import streamlit as st

game = r"""
<style>
#fb{max-width:700px;font-family:Georgia,serif;background:#fff8ea;color:#3b2a1a;padding:10px;border-radius:12px}
#fb canvas{width:100%;display:block;border-radius:10px}
#fb button{font:14px Georgia,serif;margin:6px 4px 0 0;padding:7px 10px;border:1px solid #b9976a;border-radius:7px;background:#fff;color:#3b2a1a;cursor:pointer}
#fb button.on{background:#9c4a1f;color:#fff}
#board{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;background:#c9a56b;padding:6px;border-radius:10px;margin-top:8px}
#fb #board button{margin:0;padding:0;height:42px;font-size:20px;background:#ecd6a8}
</style>
<div id="fb">
  <h3>Build your Al Fahidi Fort</h3>
  <canvas id="screen" width="700" height="420"></canvas>
  <div id="status" style="margin-top:6px"></div>
  <div id="tools"><b>Blocks: </b></div>
  <div id="board"></div>
  <div id="mats"><b>Material: </b></div>
  <div id="ages"><b>Time: </b></div>
  <button id="clear">Clear board</button><button id="finish">Finish and learn</button>
  <div id="facts" hidden>
    <h3>Al Fahidi Fort</h3>
    <p>Built in 1787, Al Fahidi Fort is Dubai's oldest standing building. It was made of coral stone and gypsum and has towers at three of its corners. It defended the settlement by the Creek and was the seat of government. In 1971 it became Dubai's first museum, and it reopened after restoration in November 2026.</p>
    <h3>More about Dubai</h3>
    <ul>
      <li>Before oil, the town lived by pearling, fishing and trade.</li>
      <li>Wooden boats called abras still carry people across Dubai Creek.</li>
      <li>Wind towers (barjeel) cooled homes long before air conditioning.</li>
      <li>Burj Khalifa, at 828 metres, is the world's tallest building.</li>
    </ul>
    <p><i>The materials and future ages in this game are imagination, not history.</i></p>
  </div>
</div>
<script>
(()=>{
const $ = id => document.getElementById(id);
const ctx = $("screen").getContext("2d");
const COLS=10, ROWS=6, W=70, D=34, TOP=175;
const grid = Array(COLS*ROWS).fill(null);
const blocks = {gate:"🚪",wall:"🧱",tower:"🗼",palm:"🌴",water:"💧",erase:"❌"};
const materials = {Sandstone:["#d9b070","#efd29c","#a87d45"], Marble:["#e9e6df","#ffffff","#bab5ab"],
  "Grey stone":["#92938f","#b4b5b0","#666762"], "Coral stone":["#d8a58c","#eec7b2","#a8745d"]};
const ages = ["Today","+400 years","+1000 years","+3000 years"];
let tool="wall", mat="Sandstone", age=0;

function choices(box, names, current, pick){
  names.forEach((n,i)=>{
    const b=document.createElement("button");
    b.textContent = blocks[n] ? blocks[n]+" "+n : n;
    if(n===current) b.className="on";
    b.onclick=()=>{ $(box).querySelectorAll("button").forEach(x=>x.className=""); b.className="on"; pick(n,i); };
    $(box).appendChild(b);
  });
}
choices("tools", Object.keys(blocks), tool, n=>tool=n);
choices("mats", Object.keys(materials), mat, n=>mat=n);
choices("ages", ages, ages[0], (n,i)=>{age=i; status();});

grid.forEach((_,i)=>{
  const b=document.createElement("button");
  b.setAttribute("aria-label","square "+(i+1));
  b.onclick=()=>{ grid[i] = tool==="erase" ? null : tool; b.textContent = grid[i] ? blocks[grid[i]] : ""; status(); };
  $("board").appendChild(b);
});

const at=(c,r)=> c<0||r<0||c>=COLS||r>=ROWS ? null : grid[r*COLS+c];
const isFort=t=>t==="gate"||t==="wall"||t==="tower";

// A fort is complete when ONE connected group has a gate, 2 towers and 3 walls
function complete(){
  const seen=new Set();
  return grid.some((t,i)=>{
    if(!isFort(t)||seen.has(i)) return false;
    const stack=[i], n={gate:0,wall:0,tower:0}; seen.add(i);
    while(stack.length){
      const k=stack.pop(), c=k%COLS, r=Math.floor(k/COLS); n[grid[k]]++;
      [[c-1,r],[c+1,r],[c,r-1],[c,r+1]].forEach(([x,y])=>{
        const j=y*COLS+x;
        if(isFort(at(x,y))&&!seen.has(j)){seen.add(j);stack.push(j);}
      });
    }
    return n.gate>=1&&n.tower>=2&&n.wall>=3;
  }) && grid.includes("water") && grid.includes("palm");
}
function status(){
  $("status").textContent = complete()
    ? "✨ Your fort and oasis are complete! Try travelling through time."
    : "For a complete fort, join 1 gate, 2 towers and 3 walls side by side, then add water and a palm.";
}

function rect(x,y,w,h,colour){ctx.fillStyle=colour;ctx.fillRect(x,y,w,h);}
function oval(x,y,rx,ry,colour){ctx.fillStyle=colour;ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,7);ctx.fill();}
const noise=n=>Math.abs(Math.sin(n*91.7))%1;   // same "random" damage every frame

// A 3D-looking block: top face, front face, cracks
function block(x,y,w,d,h,seed){
  const [front,top,shade]=materials[mat];
  if(age===3) h*=0.25+noise(seed)*0.45;
  if(age===2) h*=0.8+noise(seed)*0.2;
  rect(x,y-h,w,d,top);
  rect(x,y+d-h,w,h,front);
  rect(x,y+d-4,w,4,shade);
  ctx.strokeStyle=shade; ctx.lineWidth=1.5;
  for(let k=0;k<age*2;k++){
    const px=x+noise(seed+k)*w, py=y+d-noise(seed+k+9)*h;
    ctx.beginPath(); ctx.moveTo(px,py); ctx.lineTo(px+4,py+6); ctx.lineTo(px,py+11); ctx.stroke();
  }
  if(age<2) for(let px=x;px+8<=x+w;px+=16) rect(px,y+d-h-7,8,7,front);
}

function fortPiece(c,r,type,x,y){
  const s=r*COLS+c+1, cx=x+W/2, cy=y+D/2;
  const L=isFort(at(c-1,r)), R=isFort(at(c+1,r)), U=isFort(at(c,r-1)), Dn=isFort(at(c,r+1));
  if(U) block(cx-10,y,20,D/2,38,s);
  const alone=!(L||R||U||Dn);
  const x1=L?x:(alone?x+8:cx-10), x2=R?x+W:(alone?x+W-8:cx+10);
  block(x1,cy-7,x2-x1,14,38,s+1);
  if(Dn) block(cx-10,cy,20,D/2,38,s+2);
  if(type==="tower"){
    block(cx-23,cy-11,46,22,80,s+3);
    if(age<2){ rect(cx-4,cy-45,8,14,"#4a3322"); rect(cx,cy-108,2,28,"#555"); rect(cx+2,cy-108,18,11,"#b3261e"); }
  }
  if(type==="gate"){
    block(cx-27,cy-8,54,18,58,s+4);
    const base=cy+10, tall=age===3?12:24;
    rect(cx-12,base-tall,24,tall,"#5a3517"); oval(cx,base-tall,12,10,"#5a3517");
  }
}

function water(c,r,x,y,t){
  const colour=["#2fa7c4","#5b97a0","#8f8a68","#a98d62"][age];
  const rx=age===2?24:34, ry=age===2?11:18, cx=x+W/2, cy=y+D/2;
  oval(cx,cy,rx,ry,colour);
  if(at(c+1,r)==="water") rect(cx,cy-ry+3,W,ry*2-6,colour);
  if(at(c,r+1)==="water") rect(cx-rx+6,cy,rx*2-12,D,colour);
  if(age<2) rect(cx-14+Math.sin(t/500+c)*8,cy,18,2,"#d8f6ff");
}

function palm(c,r,x,y,t){
  const cx=x+W/2, base=y+D/2+6;
  const oasis=[at(c-1,r),at(c+1,r),at(c,r-1),at(c,r+1)].includes("water");
  const h=oasis?72:56, sway=Math.sin(t/700+c)*(age+1)*2;
  ctx.strokeStyle="#7a5230"; ctx.lineWidth=7;
  ctx.beginPath(); ctx.moveTo(cx,base);
  ctx.quadraticCurveTo(cx+10,base-h/2,cx+sway,base-(age===3?h/2:h)); ctx.stroke();
  if(age===3) return;
  ctx.strokeStyle=["#2f7d32","#71813a","#9a7b3c"][age]; ctx.lineWidth=age===2?3:6;
  [[-30,8],[-22,-14],[0,-20],[22,-14],[30,8]].forEach(([dx,dy])=>{
    ctx.beginPath(); ctx.moveTo(cx+sway,base-h);
    ctx.quadraticCurveTo(cx+sway+dx/2,base-h+dy-10,cx+sway+dx,base-h+dy); ctx.stroke();
  });
  if(oasis&&age<2) for(let k=-2;k<3;k++) oval(cx+k*9,base+3,7,5,"#4f9a45");
}

function draw(t){
  const sky=[["#58b7f0","#d9f1ff"],["#c9a36b","#f3dfb4"],["#7a3318","#e29a4a"],["#110d2e","#6b4560"]][age];
  const g=ctx.createLinearGradient(0,0,0,150); g.addColorStop(0,sky[0]); g.addColorStop(1,sky[1]);
  rect(0,0,700,420,g);
  oval(600,60,28,28,["#ffe15a","#f5c46a","#d9572b","#e8e4d4"][age]);
  if(age===1) for(let k=0;k<4;k++) oval((k*210+t/60)%800-50,45+k%2*25,50,14,"#f7ead0");
  if(age===3) for(let k=0;k<40;k++) rect(noise(k)*700,noise(k+50)*100,2,2,"#fff");
  const sand=["#e8c987","#cfb07a","#b9854b","#80664f"][age];
  oval(150,160,260,35,sand); oval(520,165,300,45,sand); rect(0,150,700,270,sand);

  for(let r=0;r<ROWS;r++) for(let c=0;c<COLS;c++) if(at(c,r)==="water") water(c,r,c*W,TOP+r*D,t);
  for(let r=0;r<ROWS;r++) for(let c=0;c<COLS;c++){
    const type=at(c,r), x=c*W, y=TOP+r*D;
    if(isFort(type)) fortPiece(c,r,type,x,y);
    if(type==="palm") palm(c,r,x,y,t);
    if(age===3&&isFort(type)) for(let k=0;k<4;k++) oval(x+noise(c+r*10+k)*W,y+D+noise(k+c)*8,6,4,materials[mat][2]);
  }
  if(age===0&&complete()) for(let k=0;k<3;k++){            // birds over a finished fort
    const bx=(t/20+k*60)%760-30, by=60+k*14;
    ctx.strokeStyle="#333"; ctx.lineWidth=2; ctx.beginPath();
    ctx.moveTo(bx-8,by); ctx.lineTo(bx,by+5); ctx.lineTo(bx+8,by); ctx.stroke();
  }
  if(age===2) for(let k=0;k<160;k++) rect((noise(k)*700+t/3)%700,noise(k+7)*420,9,2,"rgba(255,215,150,.65)");
  $("screen").style.filter = age===1 ? "sepia(.55)" : "none";
  requestAnimationFrame(draw);
}

$("clear").onclick=()=>{ grid.fill(null); $("board").querySelectorAll("button").forEach(b=>b.textContent=""); $("facts").hidden=true; status(); };
$("finish").onclick=()=>{ $("facts").hidden=false; $("facts").scrollIntoView({behavior:"smooth"}); };
status(); requestAnimationFrame(draw);
})();
</script>
"""

st.iframe(game, height=1350)
