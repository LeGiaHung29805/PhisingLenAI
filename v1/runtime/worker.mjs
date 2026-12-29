// Isolated interpreter. The message never becomes Python source. No third-party loader or network API.
import { loadPyodide } from './pyodide.mjs'
async function prepare() {
  const base = new URL('./', import.meta.url)
  const [py, files] = await Promise.all([
    loadPyodide({ indexURL: base.href }),
    fetch(new URL('engine.json', base)).then((r) => r.json()),
  ])
  const dir = '/home/pyodide/agents/'
  py.FS.mkdirTree(dir)
  py.FS.writeFile(dir + '__init__.py', '')
  for (const [name, contents] of Object.entries(files)) {
    if (!/^(?:vn_scope8[12]?\/)?[a-z0-9_]+(?:\.vi)?\.(?:py|json)$/.test(name)) throw Error('profile')
    const path = dir + name
    py.FS.mkdirTree(path.slice(0, path.lastIndexOf('/')))
    py.FS.writeFile(path, contents)
  }
  py.runPython('import json\nfrom agents.local_input import propose')
  return py
}
let runtime
self.onmessage = async ({ data }) => {
  try {
    const py = await (runtime ??= prepare())
    py.globals.set('payload', JSON.stringify(data))
    try {
      self.postMessage({ proposal: JSON.parse(py.runPython('json.dumps(propose(**json.loads(payload)))')) })
    } finally {
      py.globals.delete('payload')
    }
  } catch {
    self.postMessage({ unavailable: true })
  }
}
