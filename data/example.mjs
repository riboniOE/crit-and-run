// Calculates the ten ready-made heroes from the data and compares them with their printed cards.
// Run it with: node data/example.mjs
// Your app can calculate its hero sheet the same way. When the rules change, only the data changes.
import { readFileSync } from 'node:fs';
import { deepStrictEqual } from 'node:assert';

const load = name => JSON.parse(readFileSync(new URL(`${name}.json`, import.meta.url), 'utf8'));
const sheet = load('sheet').hero, abilities = load('abilities'), items = load('items'), { heroes } = load('heroes');
const find = (list, id) => list.find(entry => entry.id === id);

// A formula such as "10 + reflex + bonus.defense". values holds the attributes, the level, bonus and skills.
function evaluate(formula, values) {
  const ready = formula.replace(/\b(bonus|skills)\.(\w+)/g, (_, group, key) => `(${values[group][key] ?? 0})`)
    .replace(/\b(body|reflex|mind|social|level)\b/g, name => `(${values[name]})`);
  return new Function('min', 'max', `return ${ready}`)(Math.min, Math.max);
}

export function calculate(hero) {
  const attributes = { body: 0, reflex: 0, mind: 0, social: 0, ...hero.start.attributes };
  const training = Object.fromEntries(sheet.skills.map(skill => [skill.id, 'untrained']));
  for (const skill of hero.start.trained) training[skill] = 'trained';

  // Choices made with abilities: an attribute, a skill, or weapon types
  const picks = [...hero.classAbilities.map(id => find(abilities.class, id)),
    ...hero.universalAbilities.map(pick => ({ ...find(abilities.universal, pick.id), choice: pick.choice }))];
  const weaponTypes = [];
  for (const { choose, choice, effect } of picks) {
    if (choose?.what === 'attribute') attributes[choice] += effect.choiceBonus;
    if (choose?.what === 'skill') training[choice] = choose.to;
    if (choose?.what === 'weaponType') weaponTypes.push(...[choice].flat());
  }

  // Modifiers of abilities, armor and shield
  const skills = Object.fromEntries(Object.entries(training).map(([skill, level]) => [skill, find(sheet.training, level).bonus]));
  const worn = [find(items.armor, hero.gear.armor), hero.gear.shield && find(items.armor, 'shield')].filter(Boolean);
  const bonus = {};
  for (const { stat, add } of [...picks, ...worn].flatMap(entry => entry.modifiers ?? [])) {
    if (stat.startsWith('skills.')) skills[stat.slice(7)] += add;
    else bonus[stat] = (bonus[stat] ?? 0) + add;
  }

  // The numbers on the sheet
  const values = { ...attributes, level: hero.level, bonus, skills }, result = { attributes };
  for (const field of sheet.fields) if (field.type === 'formula') result[field.id] = evaluate(field.formula, values);

  // Attacks: Fire Bolt and the weapons
  const attack = (id, ap, range, a, extra = 0) => ({ id, ap, toHit: attributes[a.attribute] + skills[a.skill] + extra,
    damage: a.damage, damageBonus: a.damageBonus + attributes[a.attribute] + extra, range, aimMax: a.aimMax, critFrom: a.critFrom });
  result.attacks = picks.filter(pick => pick.attack).map(pick => attack(pick.id, pick.ap, pick.range, pick.attack));
  for (const { id } of hero.gear.weapons) {
    const weapon = find(items.weapons, id);
    result.attacks.push(attack(id, weapon.ap, weapon.range, weapon, weaponTypes.filter(type => type === weapon.type).length));
  }
  return result;
}

for (const hero of heroes) {
  deepStrictEqual(calculate(hero), hero.expected);
  console.log(`${hero.name}: level ${hero.level}, ${hero.expected.maxHp} HP, Defense ${hero.expected.defense}. Same as the card.`);
}
