"""M2 lease and replay checks against PostgreSQL with two restricted worker pools."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Barrier
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from phisinglenai.api.dependencies import Principal, owned_assessment
from phisinglenai.api.errors import Failure
from phisinglenai.api.settings import Settings
from phisinglenai.observability.service import Telemetry
from phisinglenai.persistence import Database
from phisinglenai.persistence.idempotency import Claim, Replay, claim, complete, fail, tombstone
from tests.api.test_context import scenario  # noqa: F401 — shared P0 fixture


@dataclass(frozen=True)
class Request:
    principal: Principal
    assessment: UUID
    session: UUID
    key: str

    def reserve(self, engine, trace, *, revision=0):
        payload = {"session": str(self.session), "revision": revision}
        return claim(engine, Settings(env="test"), self.principal, "verify_answer",
                     self.key, payload, trace)

    def write(self, conn):
        # The restricted M2 role may advance a session, but cannot write P1.
        # Increment rather than overwrite so duplicate commits are observable.
        return conn.execute(text("""
            UPDATE app.verification_session SET revision = revision + 1
             WHERE id = :sid AND owner_id = :owner RETURNING assessment_id
        """), {"sid": self.session, "owner": self.principal.id}).scalar_one()

    def revision(self, engine):
        with engine.connect() as conn:
            return conn.execute(text("SELECT revision FROM app.verification_session WHERE id = :sid"),
                                {"sid": self.session}).scalar_one()


@pytest.fixture
def command(scenario):
    _, _, sid, aid, owner, _ = scenario
    return Request(Principal(owner, "USER"), aid, sid, str(uuid4()))


@pytest.fixture
def peer(access_db):
    worker = Database(access_db.runtime_dsn, pool_size=1)
    try:
        yield worker.engine
    finally:
        worker.close()


def attempt():
    return Telemetry().start("verify_answer")


def expire_lease(conn, ticket):
    assert conn.execute(text("""
        UPDATE app.idempotency SET lease_until = clock_timestamp() - interval '1 second'
         WHERE generation = :generation
    """), {"generation": ticket.generation}).rowcount == 1


def test_two_workers_claim_once_and_commit_once(access_db, peer, command):
    first = access_db.runtime.engine
    workers = (first, peer)
    both = Barrier(2, timeout=10)

    def reserve(engine):
        both.wait()
        try:
            return command.reserve(engine, attempt())
        except Failure as error:
            return error

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(reserve, workers))
    ticket, = [value for value in results if isinstance(value, Claim)]
    denied, = [value for value in results if isinstance(value, Failure)]
    assert denied.status == 409 and denied.code == "REQUEST_IN_PROGRESS"
    assert 0 < denied.retry_after <= Settings().lease_seconds

    def commit(engine):
        both.wait()
        try:
            return complete(engine, ticket, command.write, attempt())
        except Failure as error:
            return error.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert set(pool.map(commit, workers)) == {command.assessment, 409}
    assert command.revision(first) == 1
    assert command.reserve(peer, attempt()) == Replay(command.assessment)


def test_lease_takeover_fences_straggler_and_stale_fail(access_db, peer, command):
    worker = access_db.runtime.engine
    old = command.reserve(worker, attempt())
    with access_db.owner.engine.begin() as conn:
        expire_lease(conn, old)
    current = command.reserve(peer, attempt())
    assert current.generation != old.generation
    with pytest.raises(Failure) as stale:
        complete(worker, old, lambda _: pytest.fail("stale callback ran"), attempt())
    assert stale.value.status == 409
    with pytest.raises(Failure) as stale_fail:
        fail(worker, old, attempt())
    assert stale_fail.value.status == 409
    complete(peer, current, command.write, attempt())
    assert command.revision(worker) == 1


def test_lease_expiring_during_write_rolls_back_effect(access_db, peer, command):
    worker = access_db.runtime.engine
    ticket = command.reserve(worker, attempt())

    def late_write(conn):
        resource = command.write(conn)
        # Force the deadline to pass between the two fences without sleeping.
        expire_lease(conn, ticket)
        return resource

    with pytest.raises(Failure) as lost:
        complete(worker, ticket, late_write, attempt())
    assert lost.value.status == 409
    assert command.revision(peer) == 0
    with access_db.owner.engine.begin() as conn:
        expire_lease(conn, ticket)
    complete(peer, command.reserve(peer, attempt()), command.write, attempt())
    assert command.revision(worker) == 1


def test_rollback_fail_new_generation_and_restart_replay(access_db, peer, command):
    worker = access_db.runtime.engine
    ticket = command.reserve(worker, attempt())

    def interrupted(conn):
        command.write(conn)
        conn.invalidate()
        raise ConnectionError('simulated lost worker')

    with pytest.raises(ConnectionError):
        complete(worker, ticket, interrupted, attempt())
    assert command.revision(peer) == 0
    fail(worker, ticket, attempt())
    current = command.reserve(peer, attempt())
    assert current.generation != ticket.generation

    # Commit succeeded, but the caller never received the response. Discard
    # the whole connection pool and retry solely from committed state.
    complete(peer, current, command.write, attempt())
    peer.dispose()
    retry = attempt()
    assert command.reserve(peer, retry) == Replay(command.assessment)
    with worker.connect() as conn:
        assert retry.root_trace_id == owned_assessment(conn, command.principal.id, command.assessment)
    assert retry.trace_id != retry.root_trace_id
    assert command.revision(worker) == 1


def test_payload_mismatch_conflicts_before_and_after_commit(access_db, peer, command):
    worker = access_db.runtime.engine
    ticket = command.reserve(worker, attempt())
    for committed in (False, True):
        if committed:
            complete(worker, ticket, command.write, attempt())
        with pytest.raises(Failure) as mismatch:
            command.reserve(peer, attempt(), revision=1)
        assert mismatch.value.status == 409
        assert mismatch.value.retry_after is None
    assert command.revision(peer) == 1


@pytest.mark.parametrize("revoke_after_commit", [False, True])
def test_role_loss_denies_completion_and_replay(access_db, command, revoke_after_commit):
    engine = access_db.runtime.engine
    ticket = command.reserve(engine, attempt())
    if revoke_after_commit:
        complete(engine, ticket, command.write, attempt())
    with access_db.owner.engine.begin() as conn:
        conn.execute(text("DELETE FROM app.role_grant WHERE principal_id = :owner"),
                     {"owner": command.principal.id})
    denied_trace = attempt()
    with pytest.raises(Failure) as denied:
        if revoke_after_commit:
            command.reserve(engine, denied_trace)
        else:
            complete(engine, ticket, command.write, denied_trace)
    assert denied.value.status == 403 and denied_trace.root_trace_id is None
    assert command.revision(engine) == int(revoke_after_commit)


def test_owner_scope_and_replay_reauthorization(access_db, command):
    engine = access_db.runtime.engine
    ticket = command.reserve(engine, attempt())
    complete(engine, ticket, command.write, attempt())
    other = uuid4()
    with access_db.owner.engine.begin() as conn:
        conn.execute(text("INSERT INTO app.principal(id,subject) VALUES (:id,:sub)"),
                     {"id": other, "sub": str(other)})
        conn.execute(text("INSERT INTO app.role_grant VALUES (:id,'USER')"), {"id": other})
    same_key = Request(Principal(other, "USER"), command.assessment, command.session, command.key)
    own_ticket = same_key.reserve(engine, attempt())
    assert isinstance(own_ticket, Claim)

    # Simulate a stale pointer in the second owner's ledger. A replay must
    # recheck ownership even when an existing key and hash match.
    with access_db.owner.engine.begin() as conn:
        conn.execute(text("""
            UPDATE app.idempotency SET resource_id = :aid, status = 'COMPLETE'
             WHERE generation = :generation
        """), {"aid": command.assessment, "generation": own_ticket.generation})
    retry = attempt()
    with pytest.raises(Failure) as denied:
        same_key.reserve(engine, retry)
    assert denied.value.status == 404 and retry.root_trace_id is None
    assert command.reserve(engine, attempt()) == Replay(command.assessment)


def test_tombstone_blocks_replay_after_deletion(access_db, peer, command):
    engine = access_db.runtime.engine
    ticket = command.reserve(engine, attempt())
    complete(engine, ticket, command.write, attempt())
    with access_db.owner.engine.begin() as conn:
        assert tombstone(conn, command.principal, command.assessment) == 1
        conn.execute(text("DELETE FROM app.assessment WHERE id = :id"), {"id": command.assessment})
    with pytest.raises(Failure) as gone:
        command.reserve(peer, attempt())
    assert gone.value.status == 410
    with peer.connect() as conn:
        status, resource, retained = conn.execute(text("""
            SELECT status, resource_id, expires_at >= now() + interval '89 days'
            FROM app.idempotency WHERE owner_id = :owner AND key = :key
        """), {"owner": command.principal.id, "key": command.key}).one()
    assert (status, resource, retained) == ("DELETED", None, True)
