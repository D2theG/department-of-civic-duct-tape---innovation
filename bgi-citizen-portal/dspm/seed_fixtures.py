#!/usr/bin/env python3
"""Deterministic DSPM fixture seeder for the BGI Citizen Portal (DCDTI-STD-001 §4.3, §6.4).

Generates purely fictitious citizen records and uploads them to each
environment's storage account (container `bgi-citizen-filings`) with the Core
Five taxonomy as Blob index tags.

Per environment (rows: dev 15, stage 75, prod 250):

  filings/rebate-filings-<env>.csv            CSV rebate filings              data_class=citizen-pii-synthetic
  exports/applicants-<env>.json               JSON applicant export           data_class=citizen-pii-synthetic
  backups/portal-shadow-<env>.sqlite          unmanaged SQLite shadow backup  data_class=citizen-pii-synthetic
  public-forms/omb-form-00-duct-blank-instructions.txt   zero-PII control     data_class=public
  memos/bgi-safety-memo-2019-02-99haz.md      CUI-marked memo (dev only)      data_class=internal (deliberately under-declared)

Every value is fake and built to be recognisable as such:
  * citizen IDs     BGI-CID-XXXXXXXX (lab-specific pattern)
  * tax IDs         666-XX-XXXX: area 666 is never issued as an SSN
  * payment tokens  Luhn-valid 16-digit numbers on the 400000 test prefix
  * contacts        @citizen.example e-mail, 555-01XX phone numbers (reserved fictional range)

Same input, same output: each env uses a fixed RNG seed, so re-runs overwrite
identical files.

Usage:
  # preview locally, no Azure needed
  python3 dspm/seed_fixtures.py --lab-owner jane-doe --out build/dspm

  # upload (az login, or CI OIDC via DefaultAzureCredential)
  terraform -chdir=infra/terraform output -json k8s_env > build/k8s_env.json
  python3 dspm/seed_fixtures.py --lab-owner jane-doe --k8s-env build/k8s_env.json

Upload needs `pip install azure-identity azure-storage-blob`, plus Storage Blob
Data Contributor and the lab's "Blob Index Tag Writer" role on each account
(both granted by Terraform to the deployer and the CI identity).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import random
import re
import sqlite3
import sys
import tempfile
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMO = ROOT / "overlays/bgi-portal/ftp/bgi-safety-memo-2019-02-99haz.md"

ENVS = {
    "dev": {"criticality": "low", "rows": 15},
    "stage": {"criticality": "medium", "rows": 75},
    "prod": {"criticality": "high", "rows": 250},
}
SEED_VERSION = "v1"  # bump to regenerate different (but still deterministic) data

FIRST = ["Avery", "Jordan", "Riley", "Casey", "Morgan", "Quinn", "Rowan", "Harper", "Emerson", "Skyler",
         "Dakota", "Reese", "Parker", "Sawyer", "Finley", "Hayden", "Kendall", "Logan", "Peyton", "Sage"]
LAST = ["Adhesio", "Bindwell", "Clampton", "Ductworth", "Fastenby", "Gluestone", "Holdfast", "Latchford",
        "Mendham", "Patchett", "Rivetson", "Sealey", "Stickney", "Tackett", "Tapeley", "Velcroft"]
STREETS = ["Duct Tape Ln", "Pothole Pkwy", "Red Tape Rd", "Provisional Ave", "Waiver Way", "Adhesive Ct",
           "Good Intentions Blvd", "Cardboard Cir"]
CITIES = ["Stickyville", "Tapersburg", "Lower Clampton", "Port Patchwell", "New Adhesia"]
FORMS = ["27B/6", "EZ-NOPE", "PPB-T1", "KIOSK-LA", "ZTA-50"]
STATUSES = ["received", "pending-subcommittee", "approved", "stamped", "lost-in-binder"]


@dataclass
class Citizen:
    citizen_id: str
    first: str
    last: str
    dob: str
    tax_id: str
    email: str
    phone: str
    street: str
    city: str
    payment_token: str


def luhn_complete(prefix_and_body: str) -> str:
    """Append the Luhn check digit."""
    total = 0
    for i, ch in enumerate(reversed(prefix_and_body)):
        d = int(ch)
        if i % 2 == 0:  # these positions are doubled once the check digit is appended
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return prefix_and_body + str((10 - total % 10) % 10)


def luhn_ok(number: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def make_citizens(env: str, n: int) -> list[Citizen]:
    rng = random.Random(f"dcdti-bgi-cpe-{env}-{SEED_VERSION}")
    out = []
    for _ in range(n):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        dob = date(1940, 1, 1) + timedelta(days=rng.randrange(0, 365 * 65))
        token = luhn_complete("400000" + "".join(str(rng.randrange(10)) for _ in range(9)))
        out.append(Citizen(
            citizen_id="BGI-CID-" + "".join(rng.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(8)),
            first=first,
            last=last,
            dob=dob.isoformat(),
            tax_id=f"666-{rng.randrange(1, 100):02d}-{rng.randrange(1, 10000):04d}",
            email=f"{first.lower()}.{last.lower()}{rng.randrange(1, 999)}@citizen.example",
            phone=f"(202) 555-01{rng.randrange(0, 100):02d}",
            street=f"{rng.randrange(1, 9999)} {rng.choice(STREETS)}",
            city=rng.choice(CITIES),
            payment_token=token,
        ))
    return out


def filings_csv(env: str, people: list[Citizen]) -> bytes:
    rng = random.Random(f"filings-{env}-{SEED_VERSION}")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["filing_id", "citizen_id", "full_name", "date_of_birth", "tax_id", "email", "phone",
                "street_address", "city", "form_type", "rebate_amount_usd", "payment_token", "status"])
    for i, p in enumerate(people, 1):
        w.writerow([f"BGI-FIL-2026-{i:05d}", p.citizen_id, f"{p.first} {p.last}", p.dob, p.tax_id, p.email,
                    p.phone, p.street, p.city, rng.choice(FORMS), f"{rng.uniform(1, 150):.2f}",
                    p.payment_token, rng.choice(STATUSES)])
    return buf.getvalue().encode()


def applicants_json(env: str, people: list[Citizen]) -> bytes:
    rng = random.Random(f"applicants-{env}-{SEED_VERSION}")
    records = [{
        "citizen_id": p.citizen_id,
        "name": {"given": p.first, "family": p.last},
        "date_of_birth": p.dob,
        "tax_id": p.tax_id,
        "contact": {"email": p.email, "phone": p.phone, "address": {"street": p.street, "city": p.city}},
        "payment": {"token": p.payment_token, "type": "sandbox-card"},
        "permits": [{"form": rng.choice(FORMS), "status": rng.choice(STATUSES)} for _ in range(rng.randint(1, 3))],
    } for p in people]
    doc = {"export": "bgi-citizen-portal applicant export", "env": env, "generated_by": "dspm/seed_fixtures.py",
           "fictitious": True, "applicants": records}
    return (json.dumps(doc, indent=2) + "\n").encode()


def shadow_sqlite(people: list[Citizen]) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "shadow.sqlite"
        con = sqlite3.connect(path)
        con.execute("""CREATE TABLE citizens (citizen_id TEXT PRIMARY KEY, first_name TEXT, last_name TEXT,
                       date_of_birth TEXT, tax_id TEXT, email TEXT, phone TEXT, street TEXT, city TEXT,
                       payment_token TEXT)""")
        con.executemany("INSERT INTO citizens VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [(p.citizen_id, p.first, p.last, p.dob, p.tax_id, p.email, p.phone, p.street, p.city,
                          p.payment_token) for p in people])
        con.commit()
        con.close()
        return path.read_bytes()


CONTROL_DOC = """OMB FORM 00-DUCT: GENERAL INSTRUCTIONS (BLANK)
Bureau of Good Intentions, Department of Civic Duct Tape & Innovation

1. Read all instructions before applying adhesive.
2. Complete Sections A through F in block capitals using a No. 2 pencil.
3. Attach one (1) sample of the tape you intend to use, no longer than six inches.
4. Submit the completed form to your nearest Requisition & Permit Operations window.
5. Retain the yellow carbon copy for your records.

This document contains no personal information and is approved for public release.
Meaning Well Since Fiscal Year 1974.
"""


def fixtures_for(env: str) -> list[tuple[str, bytes, str, str]]:
    """(blob name, content, content type, data_class) for one environment."""
    people = make_citizens(env, ENVS[env]["rows"])
    files = [
        (f"filings/rebate-filings-{env}.csv", filings_csv(env, people), "text/csv", "citizen-pii-synthetic"),
        (f"exports/applicants-{env}.json", applicants_json(env, people), "application/json", "citizen-pii-synthetic"),
        (f"backups/portal-shadow-{env}.sqlite", shadow_sqlite(people), "application/vnd.sqlite3", "citizen-pii-synthetic"),
        ("public-forms/omb-form-00-duct-blank-instructions.txt", CONTROL_DOC.encode(), "text/plain", "public"),
    ]
    if env == "dev":
        files.append((f"memos/{MEMO.name}", MEMO.read_bytes(), "text/markdown", "internal"))
    return files


def tags_for(env: str, lab_owner: str, data_class: str) -> dict[str, str]:
    return {
        "org": "dcdti",
        "division": "bgi",
        "sub_org": "cpe",
        "owned_by": "cpe",
        "env": env,
        "criticality": ENVS[env]["criticality"],
        "lab_owner": lab_owner,
        "app": "bgi-citizen-portal",
        "data_class": data_class,
    }


def self_check(env: str, files) -> None:
    """Fail loudly if the generator ever drifts from the spec's 'fictitious only' rules."""
    rows = ENVS[env]["rows"]
    csv_body = files[0][1].decode()
    lines = list(csv.DictReader(io.StringIO(csv_body)))
    assert len(lines) == rows, f"{env}: expected {rows} rows, got {len(lines)}"
    for r in lines:
        assert re.fullmatch(r"BGI-CID-[0-9A-Z]{8}", r["citizen_id"])
        assert r["tax_id"].startswith("666-"), "tax IDs must stay in the never-issued 666 area"
        assert r["email"].endswith("@citizen.example")
        assert re.fullmatch(r"\(202\) 555-01\d\d", r["phone"])
        assert luhn_ok(r["payment_token"]) and r["payment_token"].startswith("400000")
    control = [f for f in files if f[0].startswith("public-forms/")][0][1].decode()
    assert not re.search(r"BGI-CID-|\d{3}-\d{2}-\d{4}|@|\d{13,19}", control), "control file must stay PII-free"


def write_local(out: Path, env: str, lab_owner: str, files) -> None:
    base = out / env
    manifest = []
    for name, body, ctype, dclass in files:
        p = base / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body)
        manifest.append({"blob": name, "bytes": len(body), "content_type": ctype,
                         "tags": tags_for(env, lab_owner, dclass)})
    (base / "_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def upload(account: str, container: str, env: str, lab_owner: str, files) -> None:
    import os

    from azure.storage.blob import BlobServiceClient, ContentSettings

    emulator = os.environ.get("BGI_SEED_EMULATOR_CONNECTION_STRING")  # Azurite testing only
    if emulator:
        svc = BlobServiceClient.from_connection_string(emulator)
        svc.get_container_client(container).exists() or svc.create_container(container)
    else:
        from azure.identity import DefaultAzureCredential

        svc = BlobServiceClient(f"https://{account}.blob.core.windows.net", credential=DefaultAzureCredential())
    cc = svc.get_container_client(container)
    for name, body, ctype, dclass in files:
        cc.upload_blob(name, body, overwrite=True, tags=tags_for(env, lab_owner, dclass),
                       content_settings=ContentSettings(content_type=ctype))
        print(f"  {account}/{container}/{name}  ({len(body)} B, data_class={dclass})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lab-owner", required=True)
    ap.add_argument("--envs", default="dev,stage,prod")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--out", type=Path, help="write fixtures locally instead of uploading")
    g.add_argument("--k8s-env", type=Path, help="`terraform output -json k8s_env` file (storage account per env)")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z][a-z0-9-]{0,18}[a-z0-9]", a.lab_owner):
        ap.error("lab_owner must match ^[a-z][a-z0-9-]{0,18}[a-z0-9]$")
    envs = [e for e in a.envs.split(",") if e]
    for e in envs:
        if e not in ENVS:
            ap.error(f"unknown env {e}")

    targets = json.loads(a.k8s_env.read_text()) if a.k8s_env else {}
    for env in envs:
        files = fixtures_for(env)
        self_check(env, files)
        if a.out:
            write_local(a.out, env, a.lab_owner, files)
            print(f"{env}: {len(files)} fixtures -> {a.out / env}")
        else:
            t = targets[env]
            print(f"{env}: uploading {len(files)} fixtures")
            upload(t["storage_account"], t["storage_container"], env, a.lab_owner, files)
    return 0


if __name__ == "__main__":
    sys.exit(main())
