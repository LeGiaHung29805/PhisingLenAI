// Exercise old misses against the browser reader and the isolated V1 API.
// Inputs arrive via the subprocess pipe. No raw text to disk or API.
import { readFileSync } from 'node:fs'

export async function exerciseFinancial({ api, b, check, login, pages, analyze, refs, entries, key, stable, report, step }) {
  const cases = JSON.parse(readFileSync(0, 'utf8'))
  check(cases.length === 33 && process.env.PLA_V1_JOB_STACK === '1', 'isolated cases')
  await login('member')
  const page = pages.get('member')
  await page.locator('#address').waitFor()
  await page.evaluate(() => {
    window.readFinancialTest = (() => {
      const w = new Worker('/local-agent/worker.mjs', { type: 'module' })
      return (payload) => new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error('worker timeout')), 30000)
        w.onmessage = (reply) => {
          clearTimeout(timer)
          resolve(reply.data)
        }
        w.postMessage(payload)
      })
    })()
  })
  let ref
  for (const candidate of refs) {
    if ((await analyze('B1', candidate)).route === 'VERIFY') {
      ref = candidate
      break
    }
  }
  check(ref, 'assessment reference')
  const results = { INVEST: 0, RECOVERY: 0, edit: 0, withdraw: 0, unchangedP1: 0, matched: 0,
    noRepeat: 0, citations: 0, idempotent: 0 }
  const equal = (x,y) => stable([...x].sort()) === stable([...y].sort())
  for (const { topic, initial, line, expected, branch } of cases) {
    step('financial service case ' + (results.matched + 1))
    const first = await analyze('B1', ref)
    const read = b + '/assessments/' + first.assessment_id
    const created = await api('member', b + '/verify/start', {
      assessment_id: first.assessment_id, idempotency_key: key(),
    })
    const path = read + '/sessions/' + created.session_id + '/context'
    let revision = 0
    async function save({ code, retract, previous }) {
      const proposal = await api('member', path + '/proposals', {
        topic, code, object_key: 'A', retract, revision, idempotency_key: key(),
      }, 'POST', 201)
      check(proposal.revision === revision && proposal.replaces === previous, 'old value')
      const cmd = { revision, proposal_id: proposal.proposal_id, request_id: key() }
      const saved = await api('member', path + '/confirm', cmd)
      check(saved.revision === ++revision, 'revision')
      if (revision === 3) {
        const same = await api('member', path + '/confirm', cmd)
        check(same.replayed && same.revision === saved.revision, 'duplicate')
        results.idempotent++
      }
    }
    for (const code of initial) await save({ code, retract:false, previous:null })
    const before = await api('member', path)
    check(before.revision === 2 && equal(before.facts.map(f => f.code), initial), 'confirmed')
    const plan = (await api('member', read)).session.context_plan
    check(plan && !plan.options.length && equal(plan.confirmed, initial), 'initial plan')
    const reply = await page.evaluate((x) => window.readFinancialTest(x), {
      line, topic, facts:before.facts, question:plan.question,
    })
    check(reply.status === 'preview' && reply.changes.length === 1, 'worker preview')
    const change = reply.changes[0]
    check(change.topic === topic && change.retract === (branch === 'withdraw'), 'operation')
    await save(change)
    const after = await api('member', path)
    const s = (await api('member', read)).session
    check(after.revision === 3 && equal(after.facts.map(f => f.code), expected), 'persisted change')
    check(!s.context_plan.options.length && equal(s.context_plan.confirmed, expected) &&
      s.answers.length === 0, 'only finish remains')
    results.noRepeat++
    await api('member', b + '/verify/answer', {
      session_id: s.session_id, session_version: s.session_version, question_id: s.pending_question_id,
      skip: true, idempotency_key: key(),
    })
    const latest = await api('member', read)
    check(stable(latest.p1) === stable(first.p1) && latest.session.state === 'COMPLETED', 'P1')
    results.unchangedP1++
    const final = latest.session
    const want = entries.filter(e => e.topic === topic && expected.includes(e.code))
    const edition = first.versions.kb
    check(want.length === expected.length && final.advice_mode === 'TEMPLATE' &&
      final.lookup === 'MATCH' && want.every(e => final.advice.includes(e.guide)), 'advice')
    check(equal(final.citations, want.map(e => 'ITEM:' + edition + ':' + e.item_id)), 'citations')
    check(entries.filter(e => e.topic === topic && !expected.includes(e.code))
      .every(e => !final.advice.includes(e.guide)), 'stale advice')
    results.citations += final.citations.length
    results[topic]++
    results[branch]++
    results.matched++
  }
  report.financialRegression = results
}
