import {test} from 'node:test';
import assert from 'node:assert/strict';
import {CLUE_KINDS, DEFAULT_ROUTE, HIDING_SPOTS, PIECE_STOPS, prepareDetectiveCase, TILE_ORDER, TILE_SIZE} from '../assets/free-tools/editors/detective-data.mjs';
import {ATLAS_SPOTS} from '../assets/free-tools/editors/detective-artwork.mjs';
import {CHILD_FRAME, detectivePages, TILE_ROW, TILE_TAB} from '../assets/free-tools/editors/detective-layout.mjs';
import {PALETTES} from '../assets/free-tools/editors/detective-art.mjs';
import {ADDRESS_FOLD, COLOR_MASKS, drawClue, FLASHLIGHT_POSE, KEYS, MAZE_PASSAGE_MM, mazePaths, nightTrail} from '../assets/free-tools/editors/detective-puzzles.mjs';

const example={
  children:['Čeněk','Žofie','Ľubka','Štěpán'],
  adult:'teta Anežka',location:'České Budějovice',route:DEFAULT_ROUTE,
  mode:'picture',print:'color',
};
const alternate=['book','toy','bag','armchair','box','pillow'];

test('All 151,200 six-stop ordered routes have clean choices, turns, paper placement and completion',()=>{
  const keys=Object.keys(HIDING_SPOTS);
  assert.deepEqual([...ATLAS_SPOTS].sort(),[...keys].sort());
  assert.equal(keys.includes('hat'),false);
  let checked=0;
  function branch(chosen,available){
    if(chosen.length<6){
      for(const [i,spot] of available.entries())branch([...chosen,spot],available.toSpliced(i,1));
      return;
    }
    const route=chosen;
    const story=prepareDetectiveCase({...example,route});
    assert.equal(story.cards.length,6);
    for(const [i,id] of route.entries()){
      const card=story.cards[i],stop=story.placements[i];
      assert.equal(card.choices.filter((spot)=>route.includes(spot)).join(''),id);
      assert.equal(new Set(card.choices).size,3);
      assert.equal(card.choices[card.correct],card.target);
      assert.equal(card.target,id);
      assert.equal(card.kind,CLUE_KINDS[i]);
      assert.equal(stop.spot,id);
      assert.equal(stop.next,i<5?i+2:null);
      assert.equal(stop.piece,PIECE_STOPS.includes(i)?'ABCD'[PIECE_STOPS.indexOf(i)]:null);
      assert.equal(card.lead,i%4);
    }
    checked++;
  }
  branch([],keys);
  assert.equal(checked,151200);
  assert.deepEqual([...new Set(TILE_ORDER)].sort(),[0,1,2,3]);
  assert.equal(CHILD_FRAME.size,2*TILE_SIZE);
  assert.ok(TILE_TAB.width>=15&&TILE_TAB.height>=12);
  assert.ok(TILE_TAB.width<TILE_SIZE&&TILE_TAB.height<TILE_SIZE);
});

test('Main puzzles use the visual clues for their assigned sights, even on a reordered route',()=>{
  for(const route of [DEFAULT_ROUTE,alternate]){
    const story=prepareDetectiveCase({...example,route});
    for(const card of story.cards){
      const seen=[], scenery=[], parts=[], lights=[];
      const build={rect(){},polygon(){},circle(){},line(){},atmosphere(){scenery.push(true);},
        object(id,x,y,side,shadow){seen.push({id,x,y,side,shadow});},
        flashlight(...box){lights.push(box);},objectPart(id,x,y,s,half){parts.push({id,x,y,s,half});}};
      drawClue(build,card,PALETTES.color);
      if(card.kind==='coloring'){
        assert.equal(seen.length,0);
        const bitmap=COLOR_MASKS[card.target];
        assert.equal(bitmap.length,9);
        assert.ok(bitmap.flatMap((r)=>[...r]).filter((c)=>c==='#').length>=14);
      }else if(card.kind==='maze'){
        assert.deepEqual(seen.map((x)=>x.id),[card.target]);
      }else if(card.kind==='fold'){
        const {top,crease,bottom,spriteX,spriteSide}=ADDRESS_FOLD;
        assert.equal(top+bottom,crease*2);
        assert.equal(crease-top,15);
        assert.deepEqual(parts,[
          {id:card.target,x:spriteX,y:top-spriteSide/2,s:spriteSide,half:0},
          {id:card.target,x:spriteX,y:bottom,s:spriteSide,half:1},
        ]);
        assert.equal(seen.length,0);
      }else if(card.kind==='shadow'){
        const {x,y,w,h,lens}=FLASHLIGHT_POSE;
        assert.deepEqual(lights,[[x,y,w,h]]);
        assert.ok(lens[0]>x+w-3 && lens[0]<=x+w && lens[1]>y && lens[1]<y+h);
        const [shadow,...objects]=seen;
        assert.equal(shadow.shadow,true);
        assert.equal(shadow.id,card.target);
        assert.deepEqual(objects.map((x)=>x.id),card.choices);
      }else{
        assert.deepEqual(seen.map((x)=>x.id),card.choices);
        if(card.kind==='evidence'){
          assert.equal(scenery.length,1);
          const footprints=nightTrail(card.correct);
          const [a,b,size]=[seen[card.correct].x,seen[card.correct].y,seen[card.correct].side];
          const [tx,ty]=footprints.at(-1);
          assert.ok(tx>a&&tx<a+size&&ty>b&&ty<b+size);
          assert.ok(footprints.every(([x,y])=>x>4&&x<181&&y>62&&y<91));
          assert.ok(footprints.every(([x],i)=>i===0||x>footprints[i-1][0]));
        }
      }
    }
  }
  assert.equal(new Set(Object.values(COLOR_MASKS).map((lines)=>lines.join(''))).size,10);
  assert.ok(Object.values(COLOR_MASKS).every((rows)=>rows.every((r)=>r.length===9)));
  assert.equal(new Set(KEYS.map((polygon)=>JSON.stringify(polygon))).size,3);
});

const key=(point)=>point.join();
test('A real 9.2 mm passage has six dead ends and exactly one valid exit',()=>{
  assert.ok(MAZE_PASSAGE_MM>=9);
  for(let i=0;i<3;i++){
    const {entry,forks,spurs,exit}=mazePaths(i);
    const all=[entry,...forks,...spurs];
    assert.equal(spurs.length,4);
    const graph=new Map();
    for(const path of all)for(const [j,end] of path.entries()){
      if(!j)continue;
      const a=path[j-1], b=end;
      assert.ok(a[0]===b[0]||a[1]===b[1]);
      for(const [u,v] of [[a,b],[b,a]]){
        if(!graph.has(key(u)))graph.set(key(u), new Set());
        graph.get(key(u)).add(key(v));
      }
    }
    const start=key(entry[0]),goal=key(exit);
    const leaves=[...graph].filter(([,n])=>n.size===1).map(([v])=>v);
    assert.deepEqual(leaves.sort(),[start,...forks.map((f)=>key(f.at(-1))),...spurs.map((s)=>key(s.at(-1)))].sort());
    assert.equal(leaves.filter((v)=>v.startsWith('152,')).length,1);
    const graphEdges=[...graph.values()].reduce((acc,n)=>acc+n.size,0)/2;
    assert.equal(graphEdges,graph.size-1);
    const queue=[start],seen=new Set(queue);
    while(queue.length){
      for(const next of graph.get(queue.shift()))if(!seen.has(next)){seen.add(next);queue.push(next);}
    }
    assert.equal(seen.size,graph.size);
    assert.ok(seen.has(goal));
    const solution=[...entry,...forks[i].slice(1)];
    const dirs=solution.slice(1).map(([x,y],j)=>[Math.sign(x-solution[j][0]),Math.sign(y-solution[j][1])].join());
    assert.ok(dirs.slice(1).filter((d,j)=>d!==dirs[j]).length>=5);
    const segments=all.flatMap((p)=>p.slice(1).map((b,j)=>[p[j],b]));
    // Nonconnecting segments are separated even by their full white stroke widths.
    for(const [p,[a,b]] of segments.entries())for(const [q,[c,d]] of segments.entries()){
      if(q<=p || [a,b].some((v)=>[c,d].some((w)=>key(v)===key(w))))continue;
      const dim=(j)=>Math.max(0, Math.min(a[j],b[j])-Math.max(c[j],d[j]),Math.min(c[j],d[j])-Math.max(a[j],b[j]));
      assert.ok(Math.hypot(dim(0),dim(1))>MAZE_PASSAGE_MM+1.6);
    }
  }
});

test('Personalization is validated, optional, and each team member has a turn',()=>{
  for(let n=1;n<=4;n++){
    const story=prepareDetectiveCase({...example,children:example.children.slice(0,n),adult:'',location:''});
    assert.equal(story.investigator,'Inspektorka Tlapka');
    assert.equal(story.location,'');
    assert.deepEqual(story.cards.map((card)=>card.lead),[0,1,2,3,4,5].map((i)=>i%n));
  }
  assert.equal(prepareDetectiveCase({...example,children:['  Žofie  ']}).children[0],'Žofie');
  for(const [input,code] of [
    [{children:[]},'child_count'],[{children:['']} ,'child_name'],[{children:['<img>']},'child_name'],
    [{route:DEFAULT_ROUTE.toSpliced(1,1,'sofa')},'route'],[{route:DEFAULT_ROUTE.toSpliced(1,1,'unknown')},'route'],
    [{adult:'x'.repeat(37)},'adult_name'],[{location:'🎯'},'location'],[{mode:'other'},'mode'],
  ]){
    assert.throws(()=>prepareDetectiveCase({...example,...input}),{message:code});
  }
});

test('Five print-safe A4 pages separate child briefing, six cards and the parents-only answer key',async()=>{
  for(const print of ['color','ink']){
    const story=prepareDetectiveCase({...example,route:alternate,mode:'reader',print});
    const renderedCards=[];
    const renderedTiles=[];
    const art={cover:{kind:'cover'},scene(card){renderedCards.push(card.kind);return {kind:card.kind};},
      tile(q){renderedTiles.push(q);return {kind:'tile',quadrant:q};}};
    const portraits=print==='color'?[{kind:'portraitA'},null,{kind:'portraitC'},null]:[];
    const pages=detectivePages(story,art,{portraits});
    assert.deepEqual(pages.map(({width,height})=>[width,height]),Array(5).fill([210,297]));
    const allText=[];
    for(const [index,page] of pages.entries()){
      const words=[];
      const pictures=[];
      const xy=(x,y)=>{assert.ok(x>=10&&x<=200,`x=${x}`);assert.ok(y>=7&&y<=292,`y=${y}`);};
      const color=(fill)=>{
        if(print==='ink'&&fill!=='#222222')assert.match(fill,/^#([0-9a-f]{2})\1\1$/i);
      };
      const measure=(s,size)=>[...s].length*size*.53;
      await page.draw({
        rect(x,y,w,h,c){xy(x,y);xy(x+w,y+h);color(c);},
        circle(x,y,r,c){xy(x-r,y-r);xy(x+r,y+r);color(c);},
        line(x,y,xx,yy,c){xy(x,y);xy(xx,yy);color(c);},
        polygon(points,c){for(const [x,y] of points)xy(x,y);color(c);},
        text(value,x,y,{size,color:c,align}){
          const w=measure(value,size), left=x-(align==='right'?w:align==='center'?w/2:0);
          xy(left,y);xy(left+w,y);color(c);words.push(value);
        },
        image(im,x,y,w,h){xy(x,y);xy(x+w,y+h);pictures.push({type:im.kind,x,y,w,h});},
        measure,
      });
      if(index===0){
        assert.ok(words.includes('Poskládejte okno'));
        assert.deepEqual(pictures.map((x)=>x.type),print==='color'?['cover','portraitA','portraitC']:['cover']);
        assert.ok(pictures.slice(1).every((p)=>p.y>=100&&p.y<125&&p.w>=9));
        assert.doesNotMatch(words.join(' '),/Tři myší pošťačky|Kam schovat důkazy/);
      }else if(index===4){
        assert.equal(pictures.length,4);
        assert.ok(pictures.every((img,i)=>img.type==='tile'&&img.x===TILE_ROW.x+i*(TILE_SIZE+TILE_ROW.gap)&&img.w===TILE_SIZE));
        assert.match(words.join(' '),/Jen dílek D/);
        assert.match(words.join(' '),/vykukuje jen ouško/);
      }else assert.equal(pictures.length,2);
      allText.push(...words);
    }
    assert.deepEqual(renderedCards,CLUE_KINDS);
    assert.deepEqual(renderedTiles,TILE_ORDER);
    for(const name of example.children)assert.ok(allText.some((line)=>line.includes(name)));
    assert.ok(allText.includes('1. Kniha'));
    assert.ok(allText.includes('6. Polštář'));
  }
});
