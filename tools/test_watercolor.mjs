import assert from 'node:assert/strict';
import {test} from 'node:test';
import {pigments, watercolor} from '../assets/free-tools/editors/watercolor.mjs';

const width = 64;
const height = 64;
const brush = {radius: 10, wetness: 0.9, pigment: pigments.blue, mode: 'paint'};

function dryNaturally(model) {
  for (let frame = 0; frame < 180; frame++) {
    if (!model.step()) return;
  }
  assert.fail('The paper should eventually dry');
}

test('Wet pigment spreads into textured paper and eventually dries', () => {
  const model = watercolor(width, height);
  const bytes = new Uint8ClampedArray(width * height * 4);
  model.render(bytes);
  const paper = bytes.slice();
  assert.notDeepEqual(paper.slice(0, 4), paper.slice(4, 8));
  model.stamp(32, 32, brush);
  const before = model.snapshot();
  dryNaturally(model);
  const after = model.snapshot();
  const spread = after.colors.filter((density, index) => density > 0.0005 && before.colors[index] === 0);
  assert.ok(spread.length > 10, 'Pigment should move past the original brush edge');
  for (let channel = 0; channel < 3; channel++) {
    const total = (colors) => colors.reduce((sum, value, i) => i % 3 === channel ? sum + value : sum, 0);
    assert.ok(Math.abs(total(before.colors) - total(after.colors)) < 0.001, 'Diffusion conserves pigment');
  }
  assert.ok(after.moisture.every((wetness) => wetness === 0));
  assert.equal(model.step(), false);
  model.render(bytes);
  assert.notDeepEqual(bytes, paper);
});

test('Layered yellow and blue produce green, and a sponge lifts pigment', () => {
  const model = watercolor(width, height);
  const bytes = new Uint8ClampedArray(width * height * 4);
  const center = 32 * width + 32;
  model.stamp(32, 32, brush);
  model.stamp(32, 32, {...brush, pigment: pigments.yellow});
  model.render(bytes);
  const [red, green, blue] = bytes.slice(center * 4, center * 4 + 3);
  assert.ok(green > red + 20 && green > blue + 20);
  const mixed = model.snapshot();
  model.stamp(32, 32, {...brush, mode: 'blot'});
  const lifted = model.snapshot();
  assert.ok(lifted.moisture[center] < mixed.moisture[center]);
  assert.ok(lifted.colors[center * 3] < mixed.colors[center * 3]);
  model.restore(mixed);
  assert.deepEqual(model.snapshot(), mixed);
});

test('Clean water can move pigment again after it dries', () => {
  const model = watercolor(width, height);
  model.stamp(32, 32, {...brush, wetness: 0});
  dryNaturally(model);
  const onceDry = model.snapshot();
  model.stamp(41, 32, {...brush, mode: 'water', wetness: 1});
  dryNaturally(model);
  assert.ok(model.snapshot().colors.some((density, index) => density > 0.001 && onceDry.colors[index] === 0));
});
