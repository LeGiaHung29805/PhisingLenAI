// Keep synthetic SQL snapshots identical to the six Workbench fixtures.
// Default is read-only verification; --write updates seed, manifest and embedded SQL.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { createHash } = require('node:crypto');
const root = path.resolve(__dirname, '..');
const folder = path.join(root, 'docs/specs/002-hax-postgresql-handover');
const hash = x => createHash('sha256').update(x).digest('hex');
const quote = x => x == null ? 'NULL' : "'" + String(x).replaceAll("'", "''") + "'";
const html = fs.readFileSync(path.join(root, 'docs/specs/v4.1/ENG02_Workbench_v4.1.html'), 'utf8');
const context = vm.createContext({
  location: { hash: '' }, document: { getElementById() { return { innerHTML: '' }; } },
});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
const samples = JSON.parse(vm.runInContext('JSON.stringify(samples)', context));
const ids = ['parcel', 'otp', 'job', 'guide', 'short', 'qr'];
const labels = ['PHISHING', 'PHISHING', 'PHISHING', 'BENIGN', 'UNKNOWN', 'PHISHING'];
const seedPath = path.join(folder, 'database/002_seed.sql');
const manifestPath = path.join(folder, 'database/fixture-manifest.json');
const original = fs.readFileSync(seedPath, 'utf8');
const payloadHash = hash(JSON.stringify(samples));
let sql = original.replace(/('PROJECT_SYNTHETIC','APPROVED',)'[a-f0-9]{64}'/, '$1' + quote(payloadHash));
for (let i = 0; i < ids.length; i++) {
  const id = ids[i], sample = samples[i], url = 'https://' + sample[3], content = sample[4];
  const values = [id, 'eng02-synthetic-v1', id, '2026-12-17T00:00:00Z', url,
    content || null, hash(content || url), new URL(url).hostname, id, 'vi',
    content ? 'FULL' : 'URL_ONLY', labels[i]].map(quote).join(',');
  sql = sql.replace(new RegExp("^INSERT INTO research.sample .* VALUES \\('" + id + "'.*$", 'm'),
    "INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES (" + values + ',true);');
}
// UNKNOWN has no asserted supporting excerpt; positive/negative authored labels have real locators.
sql = sql.replace(/^(INSERT INTO research.annotation VALUES \('([^']+)','eng02-v4.1','(T0[1-7])','FIXTURE_AUTHOR','(YES|NO|UNKNOWN)',)'[^']*'::jsonb/gm,
  (_, prefix, id, label, value) => {
    const locator = id === 'guide' || (id === 'job' && label === 'T05') || (id === 'qr' && label === 'T07') ? 'p[1]' : 'h1[1]';
    return prefix + quote(JSON.stringify(value === 'UNKNOWN' ? [] : [{ locator, synthetic: true }])) + '::jsonb';
  });
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
manifest.fixture_payload_sha256 = payloadHash;
manifest.seed_sql_sha256 = hash(sql);
manifest.fixture_source = 'docs/specs/v4.1/ENG02_Workbench_v4.1.html#samples';
manifest.sync_command = 'node scripts/sync_workbench_dataset.cjs --write';
const manifestText = JSON.stringify(manifest, null, 2) + '\n';
const docPath = path.join(folder, 'HANDOVER.md');
const doc = fs.readFileSync(docPath, 'utf8').replace(/\r\n/g, '\n');
// SQL fences at the end are copies of runnable files; keep other examples intact.
const schema = fs.readFileSync(path.join(folder, 'database/001_schema.sql'), 'utf8').replace(/\r\n/g, '\n');
const nextDoc = doc.replace(/(## 10\.[\s\S]*?```sql\n)[\s\S]*?(\n```)/, (_, a, b) => a + schema.trimEnd() + b)
  .replace(/(## 11\.[\s\S]*?```sql\n)[\s\S]*?(\n```)/, (_, a, b) => a + sql.replace(/\r\n/g, '\n').trimEnd() + b);
if (process.argv.includes('--write')) {
  fs.writeFileSync(seedPath, sql); fs.writeFileSync(manifestPath, manifestText); fs.writeFileSync(docPath, nextDoc);
  console.log('Updated 6 Workbench snapshots, annotation locators, checksums and embedded SQL.');
} else {
  if (sql !== original || fs.readFileSync(manifestPath, 'utf8') !== manifestText || doc !== nextDoc) {
    throw Error('Workbench/seed/manifest/embedded SQL drift; run with --write and review changes.');
  }
  console.log('PASS: all 6 Workbench snapshots match SQL, hashes and embedded dataset.');
}
