// Deviation D1 (analysis/DEVIATIONS.md): the design sets of the second evaluation. Not part of the registration; it changes
// no frozen file and no frozen set.
//
// For each cohort with a cut session, the frozen function modelSet() of trial.mjs reads a merged folder: the stored runs of
// the cohort as frozen, with the files of the cut sessions replaced by the start and answer record of their rerun
// (analysis/data/lm_rerun/<cohort>/). Reading, building, measuring and filtering are the frozen code; nothing is repaired.
// The joined answer of every rerun reads as one JSON object, so rule 4 of D1 (designs read one by one) is not needed; the
// script stops if that is not so.
//
// usage:  node analysis/ops/rerun_sets.mjs freeze    writes analysis/data/sets_rerun/<generator>/<cohort>.json.gz and
//                                                    SETS_RERUN.json (once; existing files are never overwritten)
//         node analysis/ops/rerun_sets.mjs check     everything unchanged since the freeze of the rerun sets
// loadRerunSets(root, app, frozen, P) returns the sets of the second evaluation: the frozen sets, with the sets of the
// cohorts of D1 replaced.
import { copyFileSync, existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { PLAN, sha256, registration, appCheck, modelSet, loadSets, readSet, writeSet } from '../scripts/trial.mjs';
import { loadApp, checkCorpus, designChecksum } from '../scripts/withheld.mjs';
import * as LM from '../scripts/lm.mjs';
import { CUT } from './rerun_cut.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), unix = p => p.split(path.sep).join('/');
const two = n => String(n).padStart(2, '0'), genOf = c => Object.keys(PLAN.model).find(g => PLAN.model[g].includes(c));
const rerunDir = (root, c) => path.join(root, 'analysis', 'data', 'lm_rerun', c), outDir = root => path.join(root, 'analysis', 'data', 'sets_rerun');
const cohorts = () => [...new Set(CUT.map(x => x[0]))].sort((a, b) => PLAN.order.indexOf(a) - PLAN.order.indexOf(b));
const sessionsOf = c => CUT.filter(x => x[0] === c).map(x => x[1]).sort((a, b) => a - b);

// The set of one cohort for the second evaluation, built in memory, with every check of this script.
export function rerunSet(root, app, P, cohort, frozenSet) {
  const errors = [], gen = genOf(cohort), src = path.join(root, 'analysis', 'data', 'lm', cohort), rer = rerunDir(root, cohort), cut = sessionsOf(cohort), briefs = app.aufgabe.AUFGABEN.map(a => a.id);
  const tmp = mkdtempSync(path.join(os.tmpdir(), 'rerun-')), files = [];
  try {
    for (const n of readdirSync(src)) { const m = /^s(\d{2})\./.exec(n); if (m && cut.includes(+m[1])) continue; copyFileSync(path.join(src, n), path.join(tmp, n)); }
    for (const s of cut) {
      const names = readdirSync(rer).filter(n => n.startsWith(`s${two(s)}.`)).sort(), want = [`s${two(s)}.json`, `s${two(s)}.start1.json`, `s${two(s)}.stream1.jsonl`];
      if (JSON.stringify(names) !== JSON.stringify(want)) { errors.push(`${cohort} s${two(s)}: the rerun folder holds ${names.join(', ') || 'nothing'}, expected one start, one stream and one answer`); continue; }
      for (const n of names) files.push({ file: n, sha256: sha256(readFileSync(path.join(rer, n))) });
      const r = JSON.parse(readFileSync(path.join(rer, want[0]), 'utf8')), stream = readFileSync(path.join(rer, want[2]));
      if (r.deviation !== 'D1' || r.replaces.cohort !== cohort || r.replaces.session !== s) errors.push(`${cohort} s${two(s)}: not a record of deviation D1 for this session`);
      if (r.streamSha256 !== sha256(stream)) errors.push(`${cohort} s${two(s)}: the stored stream is not the stream of the record`);
      const p = LM.parseAnswer(r.answer, briefs);
      if (!p.ok) errors.push(`${cohort} s${two(s)}: the joined answer does not read as one JSON object (${p.reason}): rule 4 of D1 would be needed, and this script does not implement it`);
      copyFileSync(path.join(rer, want[0]), path.join(tmp, want[0])); copyFileSync(path.join(rer, want[1]), path.join(tmp, want[1]));
    }
    for (const n of readdirSync(rer)) { const m = /^s(\d{2})\./.exec(n); if (!m || !cut.includes(+m[1])) errors.push(`${cohort}: unexpected file in the rerun folder: ${n}`); }
    if (errors.length) return { errors };
    const R = modelSet(app, P, gen, cohort, tmp, PLAN); errors.push(...R.errors);
    if (errors.length) return { errors };
    const set = R.set;
    // Every slot and record of a session that was not rerun must be what the frozen set holds.
    const key = x => JSON.stringify(x), old = frozenSet, other = a => a.filter(x => !cut.includes(x.session));
    if (key(other(set.status)) !== key(other(old.status))) errors.push(`${cohort}: a slot of a session that was not rerun differs from the frozen set`);
    if (key(other(set.records)) !== key(other(old.records))) errors.push(`${cohort}: a design of a session that was not rerun differs from the frozen set`);
    if (set.status.filter(x => cut.includes(x.session)).length !== cut.length * 3 * LM.PER_BRIEF) errors.push(`${cohort}: the rerun sessions do not fill ${cut.length * 3 * LM.PER_BRIEF} slots`);
    if (set.scheduled !== old.scheduled || designChecksum(set.records) !== set.checksum) errors.push(`${cohort}: slots or checksum of the new set do not fit`);
    return { errors, set, files };
  } finally { rmSync(tmp, { recursive: true, force: true }); }
}

export function freezeRerunSets(root, app, P, frozen, log = () => {}) {
  const S = loadSets(root, app, frozen); if (S.errors.length) return S.errors;
  const dir = outDir(root), manifest = path.join(dir, 'SETS_RERUN.json'), errors = [], sets = [], built = [];
  if (existsSync(manifest)) return ['SETS_RERUN.json exists: the rerun sets are frozen already'];
  for (const c of cohorts()) {
    const gen = genOf(c), old = S.sets[gen].find(s => s.run === c), r = rerunSet(root, app, P, c, old); errors.push(...r.errors);
    if (r.errors.length) continue;
    built.push(r.set);
    sets.push({ generator: gen, run: c, file: `${gen}/${c}.json.gz`, sha256: sha256(JSON.stringify(r.set)), checksum: r.set.checksum, scheduled: r.set.scheduled, complete: r.set.complete, admissible: r.set.records.filter(e => e.admissible).length, statusCount: r.set.statusCount, registered: { admissible: old.records.filter(e => e.admissible).length, statusCount: old.statusCount }, sessions: sessionsOf(c), rerun: r.files });
  }
  if (errors.length) return errors;
  for (const set of built) { writeSet(path.join(dir, set.generator, `${set.run}.json.gz`), set); log(`${set.generator} ${set.run}: ${JSON.stringify(set.statusCount)}`); }
  const text = JSON.stringify({ deviation: 'D1', prereg: frozen.prereg, appTree: frozen.tree, corpus: app.korpus.pruefsumme, registeredSets: S.sha256, frozenAt: new Date().toISOString(), sets }, null, 1) + '\n';
  writeFileSync(manifest, text, { flag: 'wx' }); log('SETS_RERUN.json written · sha256 ' + sha256(text));
  return [];
}

// The sets of the second evaluation, checked against SETS_RERUN.json and rebuilt from the stored files.
export function loadRerunSets(root, app, frozen, P) {
  const S = loadSets(root, app, frozen); if (S.errors.length) return { errors: S.errors };
  const dir = outDir(root), manifest = path.join(dir, 'SETS_RERUN.json'), errors = [];
  if (!existsSync(manifest)) return { errors: ['SETS_RERUN.json is missing: the rerun sets are not frozen'] };
  const text = readFileSync(manifest, 'utf8'), M = JSON.parse(text), by = Object.fromEntries(Object.entries(S.sets).map(([g, a]) => [g, a.slice()]));
  if (M.prereg !== frozen.prereg || M.appTree !== frozen.tree || M.registeredSets !== S.sha256) errors.push('SETS_RERUN.json belongs to another registration, another app or other registered sets');
  if (JSON.stringify(M.sets.map(s => s.run)) !== JSON.stringify(cohorts())) errors.push('SETS_RERUN.json does not list exactly the cohorts of D1');
  for (const s of M.sets) {
    const file = path.join(dir, s.file); if (!existsSync(file)) { errors.push('missing: sets_rerun/' + s.file); continue; }
    const r = readSet(file); if (r.sha256 !== s.sha256) { errors.push('changed since the freeze: sets_rerun/' + s.file); continue; }
    const i = by[s.generator].findIndex(x => x.run === s.run), again = rerunSet(root, app, P, s.run, by[s.generator][i]); errors.push(...again.errors);
    if (!again.errors.length && sha256(JSON.stringify(again.set)) !== s.sha256) errors.push(`${s.run}: the stored rerun set is not what the frozen code reads from the stored files`);
    if (!again.errors.length && JSON.stringify(again.files) !== JSON.stringify(s.rerun)) errors.push(`changed since the freeze: lm_rerun/${s.run}`);
    by[s.generator][i] = r.set;
  }
  const ok = new Set([...M.sets.map(s => s.file), 'SETS_RERUN.json']), walk = d => readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
  for (const f of walk(dir).map(p => unix(path.relative(dir, p)))) if (!ok.has(f)) errors.push('file added after the freeze: sets_rerun/' + f);
  return { errors, sets: by, sha256: sha256(text), registeredSets: S.sha256, manifest: M };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = path.resolve(here, '../..'), cmd = process.argv[2], stop = e => { if (e.length) { console.error(e.map(x => 'STOP · ' + x).join('\n')); process.exit(1); } };
  const reg = registration(root), ac = appCheck(root), appDir = path.join(root, 'analysis', 'data', 'raw', 'app'), app = await loadApp(appDir), frozen = { prereg: reg.prereg, tree: ac.tree };
  stop([...reg.errors, ...ac.errors, ...checkCorpus(app.korpus)]);
  const P = await LM.loadPrompt(appDir);
  if (cmd === 'freeze') stop(freezeRerunSets(root, app, P, frozen, console.log));
  else if (cmd === 'check') { const R = loadRerunSets(root, app, frozen, P); stop(R.errors); console.log(`rerun sets frozen and unchanged · SETS_RERUN.json ${R.sha256} · ${R.manifest.sets.length} cohorts, ${CUT.length} sessions`); }
  else { console.error('usage: rerun_sets.mjs freeze | check'); process.exit(2); }
}
