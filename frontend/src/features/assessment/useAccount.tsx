import { useCallback, useEffect, useRef, useState } from 'react'
import { historyApi, RequestError, type Account, type Preferences } from '../../services/history'

type Work = (api: ReturnType<typeof historyApi>) => Promise<() => void>

// Retain an ambiguous write in memory only. Retry runs the same captured command and key.
export function useCommand({ access, logout }: Account) {
  const active = useRef<AbortController | null>(null)
  const retry = useRef<Work | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<RequestError>()
  const clear = useCallback(() => {
    active.current?.abort()
    active.current = retry.current = null
    setBusy(false)
    setError(undefined)
  }, [])
  useEffect(() => () => { active.current?.abort(); active.current = retry.current = null }, [access])
  const run = useCallback(async (command: Work) => {
    if (active.current) return
    const controller = new AbortController()
    active.current = controller
    retry.current = null
    setBusy(true)
    setError(undefined)
    try {
      const apply = await command(historyApi(access, controller.signal))
      if (!controller.signal.aborted) apply()
    } catch (reason) {
      if (controller.signal.aborted) return
      const problem = reason instanceof RequestError ? reason : new RequestError(0, 'Mất kết nối. Chưa biết yêu cầu đã hoàn tất hay chưa.')
      if (problem.status === 401) return logout(problem.message)
      if (!problem.status || problem.status >= 500 || problem.status === 429) retry.current = command
      setError(problem)
    } finally {
      if (!controller.signal.aborted) {
        active.current = null
        setBusy(false)
      }
    }
  }, [access, logout])
  const notice = error && <div className="action-error" role="alert">
    <span>{error.status === 422 ? 'Hãy kiểm tra lại lựa chọn và đối tượng.' : error.message}</span>
    {retry.current && <button type="button" className="secondary" onClick={() => retry.current && void run(retry.current)}>
      Thử lại yêu cầu
    </button>}
  </div>
  return { busy, error, notice, run, clear }
}

export function usePreferences(account: Account, enabled = true) {
  const [value, setValue] = useState<Preferences>()
  const command = useCommand(account)
  const { run } = command
  useEffect(() => {
    if (enabled) void run(async api => {
      const current = await api.preferences()
      return () => setValue(current)
    })
  }, [enabled, run])
  return { ...command, value, setValue }
}
