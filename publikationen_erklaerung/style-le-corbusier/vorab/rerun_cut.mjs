// Deviation D1 (analysis/DEVIATIONS.md): the 13 sessions of the test whose answers reached the output limit of the model
// (128,000 output tokens per response) are run once more, and this time the answer is stored in all its parts.
//
// What went wrong in the test: when a response reaches the limit, the program asks the model to resume, and the answer
// arrives in two or more parts. The frozen runner (scripts/lm_run.mjs) asked the program for its final message only
// (--output-format json) and so stored the last part alone. This script is not part of the freeze and changes nothing in it.
//
// Same as the frozen runner: prompt (checked against the checksum stored with the cut answer), system text, model, effort,
// version of the program, no tools, no settings, empty working folder, no environment variable beginning with CLAUDE, time
// limit, three sessions side by side, the ledger of start, failure and limit files, no retry for an answer.
// Different: --output-format stream-json --verbose, the whole stream is stored next to the record, and the answer is the
// text of all parts joined in their order. Folder: analysis/data/lm_rerun/<cohort>/.
//
// Usage:  node analysis/ops/rerun_cut.mjs --claude <path of the program> [--dry]
//         node analysis/ops/rerun_cut.mjs --read <stored stream>          show the parts and seams of a stored stream
import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs';
import { hostname, tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { LM_VERSION, MODEL, EFFORT, MINUTES, ATTEMPTS, PARALLEL, CLAUDE_CODE, SYSTEM_TEXT, loadPrompt, promptLM0, promptLMK, sha, runOutcome, sessionState } from '../scripts/lm.mjs';
import { loadApp } from '../scripts/withheld.mjs';

export const CUT = [['lm0-c3', 9], ['lmk-c1', 9], ['lmk-c1', 15], ['lmk-c2', 7], ['lmk-c2', 13], ['lmk-c3', 1], ['lmk-c3', 9], ['lmk-c3', 13],
  ['lmk-c4', 1], ['lmk-c4', 4], ['lmk-c4', 5], ['lmk-c5', 2], ['lmk-c5', 4]];
const RESUME = /^Output token limit hit\./;

// The parts of an answer from the stored stream: the text blocks of the model's messages in their order. A message the
// program writes itself (an error text) is no part. `resumed`: how often the program asked the model to go on.
export function readStream(text) {
  const parts = []; let result = null, resumed = 0;
  for (const line of String(text).split('\n')) {
    let x; try { x = JSON.parse(line); } catch { continue; }
    if (!x || typeof x !== 'object') continue;
    if (x.type === 'result') result = x;
    else if (x.type === 'user') { const c = x.message && x.message.content; if ((Array.isArray(c) ? c : [{ type: 'text', text: String(c || '') }]).some(b => b && b.type === 'text' && RESUME.test(b.text || ''))) resumed++; }
    else if (x.type === 'assistant') { const m = x.message || {}; if (!/^msg_/.test(String(m.id || '')) || m.model === '<synthetic>') continue;
      for (const b of m.content || []) if (b && b.type === 'text' && b.text) parts.push({ message: m.id, text: b.text }); }
  }
  return { parts, result, resumed, answer: parts.map(p => p.text).join('') };
}

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..'), lmRoot = path.join(root, 'analysis/data/lm'), outRoot = path.join(root, 'analysis/data/lm_rerun');
const O = {}; for (let i = 2; i < process.argv.length; i++) { const a = process.argv[i]; if (a === '--dry') O.dry = true; else if (a.startsWith('--')) O[a.slice(2)] = process.argv[++i]; }

const isMain = !!process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain && O.read) {
  const R = readStream(readFileSync(O.read, 'utf8'));
  console.log(`${R.parts.length} parts, resumed ${R.resumed} times, joined ${R.answer.length} characters; result: ${R.result ? `${R.result.subtype}, turns ${R.result.num_turns}, error ${!!R.result.is_error}` : 'none'}`);
  for (let i = 0; i + 1 < R.parts.length; i++) console.log(`seam ${i + 1}: …${JSON.stringify(R.parts[i].text.slice(-70))} | ${JSON.stringify(R.parts[i + 1].text.slice(0, 70))}…`);
} else if (isMain) await main();

async function main() {
  if (!O.claude || !existsSync(O.claude)) { console.error('usage: --claude <path of the program> [--dry]'); process.exit(2); }
  const versionOf = () => { try { return ((/\d+\.\d+\.\d+/.exec(spawnSync(O.claude, ['--version'], { encoding: 'utf8', timeout: 30000 }).stdout || '')) || [null])[0]; } catch { return null; } };
  if (versionOf() !== CLAUDE_CODE) { console.error(`STOP · the program reports version ${versionOf()}, fixed is ${CLAUDE_CODE}`); process.exit(2); }
  const appDir = path.join(root, 'analysis/data/raw/app'), P = await loadPrompt(appDir), app = await loadApp(appDir);
  const prompts = { 'LM-0': promptLM0(P), 'LM-K': promptLMK(P, app) }, HOST = 'm-' + sha(hostname()).slice(0, 8), problems = [], jobs = [];
  for (const [cohort, s] of CUT) {
    const generator = cohort.startsWith('lmk') ? 'LM-K' : 'LM-0', file = path.join(lmRoot, cohort, 's' + String(s).padStart(2, '0') + '.json');
    if (!existsSync(file)) { problems.push(`${cohort} s${s}: the cut answer of the test is not here (${file})`); continue; }
    const old = JSON.parse(readFileSync(file, 'utf8'));
    if (old.promptSha !== sha(prompts[generator])) problems.push(`${cohort} s${s}: the prompt differs from the one of the test (${old.promptSha} / ${sha(prompts[generator])})`);
    if (old.systemText !== SYSTEM_TEXT || old.model !== MODEL || old.effort !== EFFORT || old.claudeCode !== CLAUDE_CODE) problems.push(`${cohort} s${s}: system text, model, effort or program differ from the test`);
    if (!(old.turns > 1)) problems.push(`${cohort} s${s}: the answer of the test was not continued (turns ${old.turns}); it is not one of the cut answers`);
    jobs.push({ cohort, s, generator, dir: path.join(outRoot, cohort), replaces: { cohort, session: s, started: old.started, outputTokens: old.tokens && old.tokens.output, turns: old.turns } });
  }
  if (problems.length) { console.error(problems.map(e => 'STOP · ' + e).join('\n')); process.exit(1); }
  console.log(`${jobs.length} sessions · ${MODEL}, effort ${EFFORT} · Claude Code ${CLAUDE_CODE} · prompts LM-0 ${sha(prompts['LM-0'])}, LM-K ${sha(prompts['LM-K'])} · ${outRoot}`);
  if (O.dry) { for (const j of jobs) console.log(`  ${j.cohort} s${j.s} · ${j.generator} · test: ${j.replaces.outputTokens} output tokens in ${j.replaces.turns} turns`); return; }

  mkdirSync(outRoot, { recursive: true });
  const lockFile = path.join(outRoot, 'RUN.lock'), alive = pid => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };
  if (existsSync(lockFile)) { let L = {}; try { L = JSON.parse(readFileSync(lockFile, 'utf8')); } catch { /* held */ }
    if (L.host !== HOST || !L.pid || alive(L.pid)) { console.error(`STOP · another run holds ${lockFile}`); process.exit(2); } unlinkSync(lockFile); }
  writeFileSync(lockFile, JSON.stringify({ pid: process.pid, host: HOST, started: new Date().toISOString() }) + '\n', { flag: 'wx' });
  process.on('exit', () => { try { if (JSON.parse(readFileSync(lockFile, 'utf8')).pid === process.pid) unlinkSync(lockFile); } catch { /* gone */ } });
  for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(sig, () => process.exit(130));

  const ARGS = ['-p', '--model', MODEL, '--effort', EFFORT, '--system-prompt', SYSTEM_TEXT, '--tools', '', '--setting-sources', '', '--disable-slash-commands', '--no-session-persistence', '--output-format', 'stream-json', '--verbose'];
  const start = prompt => new Promise(done => {
    const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^CLAUDE/i.test(k))); env.DISABLE_AUTOUPDATER = '1';
    const k = spawn(O.claude, ARGS, { cwd: mkdtempSync(path.join(tmpdir(), 'lm-')), env, stdio: ['pipe', 'pipe', 'pipe'] });
    const out = []; let err = '', timeout = false; const clock = setTimeout(() => { timeout = true; k.kill(); }, MINUTES * 60000);
    k.stdout.on('data', d => out.push(d)); k.stderr.on('data', d => { err += d; });
    k.on('error', e => { clearTimeout(clock); done({ code: -1, out: Buffer.concat(out).toString('utf8'), err: String(e && e.message || e), timeout }); });
    k.on('close', code => { clearTimeout(clock); done({ code, out: Buffer.concat(out).toString('utf8'), err, timeout }); });
    k.stdin.end(prompt);
  });
  let stop = false;
  async function session(j) {
    mkdirSync(j.dir, { recursive: true });
    const prompt = prompts[j.generator], save = (name, rec) => writeFileSync(path.join(j.dir, name), typeof rec === 'string' ? rec : JSON.stringify(rec, null, 1) + '\n', { flag: 'wx' });
    const head = { lmVersion: LM_VERSION, deviation: 'D1', generator: j.generator, cohort: j.cohort, session: j.s, model: MODEL, effort: EFFORT, claudeCode: CLAUDE_CODE, promptSha: sha(prompt), systemText: SYSTEM_TEXT, host: HOST, replaces: j.replaces };
    for (;;) {
      const st = sessionState(readdirSync(j.dir), j.s), tag = `${j.cohort} s${j.s}`;
      if (st.interrupted) { const begun = JSON.parse(readFileSync(path.join(j.dir, st.lastStart), 'utf8'));
        save(st.nextFailure, { ...head, run: st.starts, attempt: st.failures + 1, outcome: 'failure', interrupted: true, started: begun.started, answer: null, stderr: 'the run was interrupted before its outcome was stored' });
        console.log(`${tag}: start ${st.starts} had no stored outcome; recorded as technical failure ${st.failures + 1} of ${ATTEMPTS}`); continue; }
      if (st.state === 'answer') { console.log(`${tag}: answer exists, not run again`); return; }
      if (st.state === 'lost') { console.log(`${tag}: lost after ${ATTEMPTS} technical failures`); return; }
      if (stop) return;
      if (versionOf() !== CLAUDE_CODE) { console.error(`${tag}: the program reports another version than ${CLAUDE_CODE}; the run stops`); stop = true; return; }
      const started = new Date(), run = st.starts + 1;
      save(st.nextStart, { ...head, run, attempt: st.failures + 1, started: started.toISOString(), pid: process.pid });
      const r = await start(prompt), R = readStream(r.out), o = R.result, u = o && o.usage || {};
      // the outcome by the frozen rule, read with the joined answer in the place of the program's final message
      const outcome = runOutcome({ result: o ? { ...o, result: o.is_error ? o.result : R.answer } : null, timeout: r.timeout, stderr: r.err, code: r.code });
      const p = 's' + String(j.s).padStart(2, '0'), streamFile = `${p}.stream${run}.jsonl`;
      save(streamFile, r.out);
      const rec = { ...head, run, attempt: st.failures + 1, outcome, started: started.toISOString(), elapsedS: Math.round((Date.now() - started) / 1000), exitCode: r.code, timeout: r.timeout, isError: o ? !!o.is_error : null, subtype: o ? o.subtype || null : null,
        turns: o ? o.num_turns || 0 : null, resumed: R.resumed, parts: R.parts.map(q => ({ message: q.message, characters: q.text.length })), stream: streamFile, streamSha256: sha256(r.out),
        modelsUsed: o ? Object.fromEntries(Object.entries(o.modelUsage || {}).map(([m, v]) => [m, { input: v.inputTokens || 0, output: v.outputTokens || 0 }])) : null,
        tokens: o ? { input: u.input_tokens || 0, output: u.output_tokens || 0, cacheRead: u.cache_read_input_tokens || 0, cacheWrite: u.cache_creation_input_tokens || 0 } : null,
        costUSD: o && o.total_cost_usd != null ? o.total_cost_usd : null, finalMessage: o && typeof o.result === 'string' ? o.result : null, answer: outcome === 'answer' ? R.answer : null, stderr: outcome === 'answer' ? undefined : String(r.err).slice(0, 600) };
      save(outcome === 'answer' ? st.answerFile : outcome === 'limit' ? st.nextLimit : st.nextFailure, rec);
      const used = Object.keys(rec.modelsUsed || {});
      if ((outcome === 'answer' || used.length) && (used.length !== 1 || used[0] !== MODEL)) { console.error(`${tag}: the provider reports the model(s) ${used.join(', ') || 'none'}, fixed is ${MODEL}; the run stops`); stop = true; }
      if (outcome === 'answer') { console.log(`${tag}: answer of ${rec.answer.length} characters in ${R.parts.length} part(s) · ${rec.elapsedS} s · output tokens ${rec.tokens.output}`); return; }
      if (outcome === 'limit') { console.log(`${tag}: refused by the provider for a limit; stored, not counted; the run stops`); stop = true; return; }
      console.log(`${tag}: technical failure ${st.failures + 1} of ${ATTEMPTS} (${r.timeout ? 'time limit' : o ? String(o.result || o.subtype).slice(0, 160) : 'no result; ' + String(r.err).slice(0, 160)})`);
    }
  }
  const queue = jobs.slice(), workers = Array.from({ length: PARALLEL }, async () => { while (queue.length && !stop) await session(queue.shift()); });
  await Promise.all(workers);
  if (stop) process.exit(3);
  console.log('all sessions of the rerun have an outcome');
}
function sha256(text) { return createHash('sha256').update(text).digest('hex'); }
