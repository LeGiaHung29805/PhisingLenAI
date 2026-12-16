export async function checkHealth(signal: AbortSignal): Promise<boolean> {
  const response = await fetch('/api/v1/phishing/health', { signal })
  return response.ok && (await response.json()).status === 'ok'
}
