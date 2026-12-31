// Single issuer, private database. Authorization codes are consumed only once.
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
const db = new DatabaseSync(join(process.env.PLA_HOME, 'sessions.sqlite'))
db.exec(`CREATE TABLE IF NOT EXISTS sessions (
  kind TEXT, id TEXT, payload TEXT NOT NULL, expires INTEGER, PRIMARY KEY(kind,id));
  CREATE INDEX IF NOT EXISTS expiry ON sessions(expires);`)
const epoch = () => Math.floor(Date.now() / 1000)
const clean = () => db.prepare('DELETE FROM sessions WHERE expires <= ?').run(epoch())
clean()
setInterval(clean, 60000).unref()
export class SessionStore {
  constructor(kind) {
    this.kind = kind
  }
  async upsert(id, data, ttl) {
    db.prepare('INSERT OR REPLACE INTO sessions VALUES (?,?,?,?)').run(
      this.kind,
      id,
      JSON.stringify(data),
      typeof ttl === 'number' ? epoch() + ttl : null,
    )
  }
  async find(id) {
    return this.get('id', id)
  }
  async findByUid(uid) {
    return this.get("json_extract(payload,'$.uid')", uid)
  }
  async findByUserCode(code) {
    return this.get("json_extract(payload,'$.userCode')", code)
  }
  get(column, value) {
    const row = db
      .prepare(
        'SELECT payload FROM sessions WHERE kind=? AND ' + column + '=? AND (expires IS NULL OR expires>?)',
      )
      .get(this.kind, value, epoch())
    return row && JSON.parse(row.payload)
  }
  async consume(id) {
    const result = db
      .prepare(
        `UPDATE sessions SET payload=json_set(payload,'$.consumed',?) WHERE kind=? AND id=?
      AND json_extract(payload,'$.consumed') IS NULL AND (expires IS NULL OR expires>?)`,
      )
      .run(epoch(), this.kind, id, epoch())
    if (result.changes !== 1) throw Error('Invalid grant')
  }
  async destroy(id) {
    db.prepare('DELETE FROM sessions WHERE kind=? AND id=?').run(this.kind, id)
  }
  async revokeByGrantId(id) {
    db.prepare(
      `DELETE FROM sessions WHERE json_extract(payload,'$.grantId')=?
      AND kind IN ('AuthorizationCode','AccessToken','RefreshToken','DeviceCode','BackchannelAuthenticationRequest','PreAuthorizedCode')`,
    ).run(id)
  }
}
