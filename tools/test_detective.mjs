import {test} from 'node:test';
import assert from 'node:assert/strict';
import {DEFAULT_ROUTE, HIDING_SPOTS, prepareDetectiveCase, TILE_ORDER} from '../assets/free-tools/editors/detective-data.mjs';
import {detectivePages} from '../assets/free-tools/editors/detective-layout.mjs';

const example={
  children:['Čeněk','Žofie','Ľubka','Štěpán'],
  adult:'teta Anežka',location:'České Budějovice',route:DEFAULT_ROUTE,
  mode:'picture',print:'color',
};

test('Every real route has three distinct reachable steps and exactly one correct choice per puzzle',()=>{
  const keys=Object.keys(HIDING_SPOTS);
  const positions=new Set();
  let checked=0;
  for(const a of keys)for(const b of keys)for(const c of keys){
    const route=[a,b,c];
    if(new Set(route).size!==3)continue;
    const story=prepareDetectiveCase({...example,route});
    assert.equal(story.cards.length,4);
    for(const [i,id] of route.entries()){
      const card=story.cards[i];
      assert.deepEqual(card.choices.filter((candidate)=>route.includes(candidate)),[id]);
      assert.equal(new Set(card.choices).size,3);
      assert.equal(card.choices[card.correct],card.target);
      assert.equal(card.target,id);
      positions.add(card.correct);
    }
    assert.equal(story.cards.at(-1).target,undefined);
    checked++;
  }
  assert.equal(checked,720);
  assert.deepEqual([...positions].sort(),[0,1,2]);
  assert.deepEqual([...new Set(TILE_ORDER)].sort(),[0,1,2,3]);
});

test('Personalization is validated, optional, and each team member gets a turn',()=>{
  for(let n=1;n<=4;n++){
    const story=prepareDetectiveCase({...example,children:example.children.slice(0,n),adult:'',location:''});
    assert.equal(story.investigator,'Inspektorka Tlapka');
    assert.equal(story.location,'');
    assert.deepEqual(story.cards.map((card)=>card.lead),[0,1,2,3].map((i)=>i%n));
  }
  assert.equal(prepareDetectiveCase({...example,children:['  Žofie  ']}).children[0],'Žofie');
  for(const [input,code] of [
    [{children:[]},'child_count'],[{children:['']} ,'child_name'],[{children:['<img>']},'child_name'],
    [{route:['sofa','sofa','chair']},'route'],[{route:['sofa','chair','unknown']},'route'],
    [{adult:'x'.repeat(37)},'adult_name'],[{location:'🎯'},'location'],[{mode:'other'},'mode'],
  ]){
    assert.throws(()=>prepareDetectiveCase({...example,...input}),{message:code});
  }
});

test('Five A4 pages in both palettes, artwork and text inside printer margins',()=>{
  for(const print of ['color','ink']){
    const story=prepareDetectiveCase({...example,route:['book','towel','shoe'],mode:'reader',print});
    const pages=detectivePages(story);
    assert.deepEqual(pages.map(({width,height})=>[width,height]),Array(5).fill([210,297]));
    const allText=[];
    for(const page of pages){
      const xy=(x,y)=>{assert.ok(x>=10&&x<=200,`x=${x}`);assert.ok(y>=7&&y<=292,`y=${y}`);};
      const color=(fill)=>{
        if(print==='ink')assert.match(fill,/^#([0-9a-f]{2})\1\1$/i);
      };
      const measure=(s,size)=>[...s].length*size*.53;
      page.draw({
        rect(x,y,w,h,c){xy(x,y);xy(x+w,y+h);color(c);},
        circle(x,y,r,c){xy(x-r,y-r);xy(x+r,y+r);color(c);},
        line(x,y,xx,yy,c){xy(x,y);xy(xx,yy);color(c);},
        polygon(points,c){for(const [x,y] of points)xy(x,y);color(c);},
        text(value,x,y,{size,color:c,align}){
          xy(x,y);xy(x+(align==='right'?-1:1)*measure(value,size),y);color(c);allText.push(value);
        },
        measure,
      });
    }
    for(const name of example.children)assert.ok(allText.some((line)=>line.includes(name)));
    assert.ok(allText.includes('Karta 2: Kniha'));
    assert.ok(allText.includes('Karta 3: Ručník'));
    assert.ok(allText.includes('Karta 4: Teniska'));
  }
});
