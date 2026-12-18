export async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, { ...options, headers: { 'Content-Type': 'application/json', ...options?.headers } })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(body?.detail ? (typeof body.detail === 'string' ? body.detail : 'Invalid input') : 'Request failed')
  }
  if (response.status === 204) return undefined as T
  return response.json()
}
