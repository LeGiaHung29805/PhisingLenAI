"""Provision a dedicated runtime role without embedding credentials in SQL or argv."""

import argparse
import os

from phisinglenai.persistence import Database
from phisinglenai.persistence.grants import grant_cleanup, grant_collection, grant_observer, grant_runtime


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", required=True, help="Pre-created PostgreSQL runtime role")
    roles = parser.add_mutually_exclusive_group()
    roles.add_argument("--observer", action="store_true", help="Grant only M11 collection privileges")
    roles.add_argument("--cleanup", action="store_true", help="Grant only the M7 cleanup privileges")
    roles.add_argument("--collection", action="store_true", help="Dedicated editorial worker")
    args = parser.parse_args()
    dsn = os.environ.get("MIGRATION_DATABASE_URL")
    if not dsn:
        parser.error("Set MIGRATION_DATABASE_URL for the migration owner")
    db = Database(dsn, pool_size=1)
    try:
        with db.connect() as connection:
            grant = grant_observer if args.observer else grant_cleanup if args.cleanup else grant_runtime
            (grant_collection if args.collection else grant)(connection, args.role)
    finally:
        db.close()


if __name__ == "__main__":
    main()
