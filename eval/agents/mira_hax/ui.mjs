// Compile the checked-out React components in memory. No dev server, browser or network.
import { createRequire } from 'node:module'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../../../frontend/', import.meta.url))
const fromWeb = createRequire(new URL('../../../frontend/package.json', import.meta.url))
const { buildSync } = fromWeb('esbuild')
const request = JSON.parse(readFileSync(0, 'utf8'))
const source = `
  import React from 'react'
  import { renderToStaticMarkup } from 'react-dom/server'
  import { MiraMemory } from './src/features/verification/MiraChat'
  import { AssessmentReport } from './src/features/assessment/AssessmentReport'
  import { classify, factTopic } from './src/services/mira'
  const testId = 'dea00001-0000-4000-a000-000000000001'
  const trace = 'dea00002-0000-4000-a000-000000000002'
  const a = {
    assessment_id:testId, trace_id:trace, created_at:'2026-01-01T01:00:00Z',
    p1:{score:0.76,level:'HIGH'},mode:'B1',route:'VERIFY', max_turns:2,
    coverage:{reason:'URL_ONLY',dom:false,text:false}, status:'OK',
    evidence:[{id:'E01',source:'URL',locator:'hostname',excerpt:'hostname_length = 44', snapshot_id:testId}],
    labels:[], versions:{bundle:'test-build-id',kb:'synthetic-01',questions:'bank-01'},
  }
  function render(view) {
    const data = {...a}
    if(view==='completed') data.session={state:'COMPLETED', answers:[],session_id:testId,session_version:1,
      advice_mode:'TEMPLATE', advice:'Hãy kiểm tra qua kênh chính thức.', citations:['ITEM:synthetic-01:guard','E01']}
    if(view==='limited') Object.assign(data,{evidence:[],status:'DEGRADED',coverage:{...a.coverage,reason:'HTML_INSUFFICIENT'}})
    const report = view==='batch_error' ? {kind:'results',trace,data:[{index:0,error:{code:'NOT_READY',trace_id:trace}}]}
      : {kind:'result',trace,data}
    return renderToStaticMarkup(<MiraMemory><AssessmentReport report={report} concise={false}
      account={{}} reload={()=>{}}/></MiraMemory>)
  }
  export function probe({routes,views}) {
    return {
      routes:routes.map(({message,previous,current})=>({
        intent:classify(message,previous??undefined,true).intent, preview:factTopic(message,current)??'-'
      })),
      views:Object.fromEntries(views.map(x=>[x,render(x)]))
    }
  }
`
const result = buildSync({
  stdin: { contents: source, resolveDir: root, loader: 'tsx' },
  bundle: true, platform: 'node', format: 'cjs', write: false, jsx: 'automatic',
  packages: 'external', loader: { '.css': 'empty', '.svg': 'empty' },
  define: { 'import.meta.env': '{}', 'process.env.NODE_ENV': '"production"' },
})
const mod = { exports: {} }
new Function('module', 'exports', 'require', result.outputFiles[0].text)(mod, mod.exports, fromWeb)
process.stdout.write(JSON.stringify(mod.exports.probe(request)))
