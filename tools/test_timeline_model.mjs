import {test} from 'node:test';
import assert from 'node:assert/strict';
import {
  DEFAULT_TITLE, MAX_MILESTONES, MAX_PEOPLE, MILESTONE_TYPES, PALETTE,
  clampTimelineNode, layoutTimeline, parseDate, sampleTimeline,
} from '../assets/free-tools/editors/timeline-model.mjs';

test('strict leap years, round-trip dates and year-only records',()=>{
  assert.equal(parseDate(' 2015 ').label,'2015');
  for(const date of ['29. 2. 2000','2000-02-29','29.02.2000']) {
    assert.deepEqual(parseDate(date),{year:2000,month:2,day:29,key:20000229,label:'29. 2. 2000',iso:'2000-02-29'});
  }
  for(const bad of ['',null,2020,'29. 2. 1900','2019-02-29','2020-04-31','2020-03-00','2020-00-05',
    '2020-13-01','2020-2-29','1. 7. 99','1/7/2000','1. 01. 2000 text','0999','10000']) assert.equal(parseDate(bad),null,bad);
  assert.ok(parseDate('2000').key<parseDate('1. 1. 2000').key);
});

test('sample is editable and layouts are physically separate and chronological',()=>{
  const model=sampleTimeline();
  assert.equal(model.title,DEFAULT_TITLE);
  assert.notEqual(sampleTimeline().milestones,model.milestones);
  assert.equal(new Set(MILESTONE_TYPES.map(({id})=>id)).size,MILESTONE_TYPES.length);
  model.milestones.reverse();
  const vertical=layoutTimeline(model,'portrait'), horizontal=layoutTimeline(model,'landscape');
  assert.deepEqual([vertical.width,vertical.height,horizontal.width,horizontal.height],[210,297,297,210]);
  assert.deepEqual(vertical.nodes.map(n=>n.id),['m1','m2','m3','m4','m5']);
  assert.deepEqual(horizontal.nodes.map(n=>n.side),['top','bottom','top','bottom','top']);
  assert.deepEqual(vertical.nodes.map(n=>n.side),['left','right','left','right','left']);
  assert.equal(model.milestones[0].id,'m5');
  assert.equal(layoutTimeline({...model,milestones:[{id:'one',date:'2005'}]}).nodes[0].y,163);
});

test('no ordinary milestone adds a thread; joins start at the exact dragged node',()=>{
  const model=sampleTimeline();
  model.people[3].color='#A10BDD';
  model.people.push({id:'invalid',color:'#abcdef',joinsAt:'nowhere'});
  model.milestones.push({id:'ordinary',date:'2022',label:'Léto',type:'heart'});
  for(const orientation of ['portrait','landscape']){
    const vertical=orientation==='portrait';
    const original=layoutTimeline(model,orientation);
    const join=original.nodes.find(n=>n.id==='m4');
    const changed=clampTimelineNode(original,'m4',join.x+4,join.y-3);
    const layout=layoutTimeline(model,orientation,{m4:changed});
    const node=layout.nodes.find(n=>n.id==='m4');
    assert.deepEqual({x:node.x,y:node.y},changed);
    assert.deepEqual(node.milestone.date,'2023');
    assert.equal(layout.threads.length,5);
    const line=layout.threads.find(t=>t.id==='p4');
    assert.equal(line.color,'#a10bdd');
    assert.deepEqual(line.segs[0],['M',node.x,node.y]);
    assert.ok(line.segs.slice(1).every(s=>s[0]==='C'));
    const first=layout.threads.find(t=>t.id==='p1');
    assert.equal(first.color,PALETTE[0]);
    const axis=vertical?2:1;
    assert.ok(first.segs[0][axis]<layout.nodes[0][vertical?'y':'x']);
    assert.notEqual(first.segs[0][vertical?1:2],layout.threads[1].segs[0][vertical?1:2]);
    for(const thread of layout.threads){
      const endpoints=thread.segs.map(s=>s.at(vertical?-1:-2));
      assert.ok(endpoints.slice(1).every((v,i)=>v>endpoints[i]));
    }
  }
});

test('clamp never changes order, and a reset keeps a pinned neighbour fixed',()=>{
  for(const orientation of ['portrait','landscape']){
    const model=sampleTimeline();
    model.milestones=Array.from({length:MAX_MILESTONES},(_,i)=>({id:`test-${i}`,date:String(2010+i)}));
    model.people=Array.from({length:MAX_PEOPLE},(_,i)=>({id:`p${i}`,color:PALETTE[i],joinsAt:i<2?null:`test-${i}`}));
    const original=layoutTimeline(model,orientation);
    const isPortrait=orientation==='portrait', main=isPortrait?'y':'x', cross=isPortrait?'x':'y';
    const one=clampTimelineNode(original,'test-2',999,999);
    const two=clampTimelineNode(original,'test-3',-999,-999);
    assert.ok(one[main]<original.nodes[3][main]);
    assert.ok(two[main]>original.nodes[2][main]);
    assert.ok(one[cross]>original.nodes[2][cross]);
    assert.equal(clampTimelineNode(original,'unknown',0,0),null);
    const layout=layoutTimeline(model,orientation,{'test-2':one});
    const reset=layoutTimeline(model,orientation,{'test-2':one,'test-3':original.auto['test-3']});
    assert.equal(layout.nodes[2][main],one[main]);
    assert.equal(reset.nodes[2][main],one[main]);
    assert.ok(layout.nodes.slice(1).every((n,i)=>n[main]-layout.nodes[i][main]>=(isPortrait?12:14)-1e-8));
    assert.equal(layout.threads.length,MAX_PEOPLE);
  }
});
