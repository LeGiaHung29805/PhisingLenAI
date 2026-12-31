"""Publish a small signed-off batch of delayed labels, reference histograms and run cards.

Trusted migration-owner command. It does not fetch anything, train, change live thresholds or
open a test split. Staging files are sensitive. Never print validation details or file contents.
"""

import argparse
import os
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import text

from phisinglenai.observability.audit import digest
from phisinglenai.observability.service import _ENVS
from phisinglenai.persistence import Database

Probability = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
Version = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Label(Strict):
    assessment_id: UUID
    is_phishing: bool
    adjudicated_at: AwareDatetime
    source: Literal["INDEPENDENT_REVIEW", "VERIFIED_INCIDENT"]
    group_digest: Digest


class Reference(Strict):
    bundle_id: Version
    reference_version: Version
    frozen_at: AwareDatetime
    threshold: Probability
    bins: list[Annotated[int, Field(ge=0, le=2147483647)]] = Field(min_length=10, max_length=10)
    dom_share: Probability


class Run(Strict):
    bundle_id: Version
    run_id: Version
    data_card: Digest
    recall: Probability | None
    fpr: Probability | None
    coverage: Probability | None


class Publication(Strict):
    env: str
    reviewer_id: UUID
    verifier_id: UUID
    labels: list[Label] = Field(default_factory=list, max_length=500)
    references: list[Reference] = Field(default_factory=list, max_length=20)
    runs: list[Run] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def independent(self):
        if (
            self.env not in _ENVS
            or self.reviewer_id == self.verifier_id
            or not (self.labels or self.references or self.runs)
            or any(sum(ref.bins) == 0 for ref in self.references)
        ):
            raise ValueError("Invalid publication")
        return self


def publish(conn, publication: Publication, *, env: str) -> str:
    if publication.env != env:
        raise ValueError("Wrong environment")
    parties = {"reviewer": publication.reviewer_id, "verifier": publication.verifier_id}
    roles = conn.execute(
        text("""
        SELECT p.id FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
         WHERE p.state='ACTIVE' AND ((p.id=:reviewer AND g.role='AUDITOR')
                 OR (p.id=:verifier AND g.role='ML_ENGINEER'))
         ORDER BY p.id FOR SHARE OF p,g
    """),
        parties,
    ).all()
    if len(roles) != 2:
        raise ValueError("Inactive reviewers")
    checksum = digest(publication.model_dump())
    # An exact retry is a no-op. In particular a delayed retry cannot recreate a deleted label.
    stored = conn.scalar(
        text("""
        INSERT INTO app.ops_publication(digest,env,reviewer_id,verifier_id)
        VALUES (:digest,:env,:reviewer,:verifier) ON CONFLICT DO NOTHING RETURNING digest
    """),
        dict(parties, env=env, digest=checksum),
    )
    if not stored:
        return checksum
    now = conn.scalar(text("SELECT clock_timestamp()"))
    for label in publication.labels:
        if not conn.scalar(
            text("""
            INSERT INTO app.reviewed_outcome(assessment_id,is_phishing,adjudicated_at,source,
                                              group_digest,reviewer_id,verifier_id)
            SELECT id,:is_phishing,:adjudicated_at,:source,:group_digest,:reviewer,:verifier
              FROM app.assessment WHERE id=:assessment_id AND owner_id NOT IN (:reviewer,:verifier)
               AND created_at<=:adjudicated_at AND :adjudicated_at<=:now
               AND created_at>=:now-interval '30 days'
            RETURNING assessment_id
        """),
            dict(label.model_dump(), **parties, now=now),
        ):
            raise ValueError("Invalid target or date")
    for ref in publication.references:
        if ref.frozen_at > now:
            raise ValueError("Future reference")
        conn.execute(
            text("""
            INSERT INTO app.drift_reference(bundle_id,reference_version,bins,threshold,dom_share,frozen_at)
            VALUES (:bundle_id,:reference_version,:bins,:threshold,:dom_share,:frozen_at)
        """),
            ref.model_dump(),
        )
    for run in publication.runs:
        conn.execute(
            text("""
            INSERT INTO app.run_card(bundle_id,run_id,data_card,recall,fpr,coverage)
            VALUES (:bundle_id,:run_id,:data_card,:recall,:fpr,:coverage)
        """),
            run.model_dump(),
        )
    conn.execute(
        text("""
        INSERT INTO app.audit_event(actor_id,actor_role,action,resource,reason,result,env,trace_id,after_version,row_count)
        VALUES (:reviewer,'AUDITOR','QUALITY_PUBLISHED','QUALITY','VERIFIED','COMMITTED',:env,:trace,:hash,:n)
    """),
        dict(
            env=env,
            trace=uuid4(),
            hash=checksum,
            reviewer=publication.reviewer_id,
            n=len(publication.labels) + len(publication.references) + len(publication.runs),
        ),
    )
    return checksum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", choices=sorted(_ENVS), required=True)
    parser.add_argument("--file", type=Path, required=True)
    opts = parser.parse_args()
    db = None
    try:
        with opts.file.open("rb") as source:
            raw = source.read(1_048_577)
        if len(raw) > 1_048_576:
            raise ValueError("Oversize input")
        data = Publication.model_validate_json(raw)
        db = Database(os.environ["MIGRATION_DATABASE_URL"], pool_size=1)
        with db.engine.begin() as conn:
            receipt = publish(conn, data, env=opts.env)
        print("publication_sha256", receipt)
    except Exception:
        raise SystemExit("QUALITY_PUBLICATION_FAILED") from None
    finally:
        if db:
            db.close()


if __name__ == "__main__":
    main()
