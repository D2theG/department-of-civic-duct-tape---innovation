#!/usr/bin/env python3
"""Generate the asset tracker's SQL seed (DCDTI-STD-001 §7.4).

    python3 scripts/gen-seed.py        # rewrites db/seed/02-seed.sql

Deterministic (fixed random seed), so re-running gives the same file and the
deploy only re-runs when the data really changes. Everything is fictitious:
the 17 lab personas (identity/dcdti-user-mapping.csv) plus generated staff,
mail addresses on dcdti.example, serial numbers and license keys that are
random strings in vendor-like formats.
"""
import datetime as dt
import hashlib
import pathlib
import random

R = random.Random(20261223)
OUT = pathlib.Path(__file__).resolve().parent.parent / "db" / "seed" / "02-seed.sql"
TODAY = dt.date(2026, 12, 23)

# --- people ---------------------------------------------------------------------
# (first, last, org, sub_org, title): the personas first, in org-chart order.
PERSONAS = [
    ("Patti", "Fernandez", "dcdti", "", "Secretary of Civic Duct Tape & Innovation"),
    ("Nestor", "Wilke", "ocio", "", "Chief Tape Officer"),
    ("Megan", "Bowen", "ocio", "cso", "Director, Cyber & Sticky Operations"),
    ("Alex", "Wilber", "ocio", "cso", "Lead XSIAM SOC Analyst"),
    ("Diego", "Siciliani", "ocio", "plt", "Director, Cloud Platform Foundation"),
    ("Miriam", "Graham", "bgi", "", "Director, Bureau of Good Intentions"),
    ("Lidia", "Holloway", "bgi", "cpe", "Chief, Citizen Portal Engineering"),
    ("Johanna", "Lorenz", "bgi", "cpe", "Lead Portal Engineer"),
    ("Joni", "Sherman", "bgi", "cpe", "AppSec & QA Engineer"),
    ("Grady", "Archie", "bgi", "cpe", "Portal UX Designer"),
    ("Adele", "Vance", "bgi", "rpo", "Chief, Requisition & Permit Operations"),
    ("Lynne", "Robbins", "bgi", "rpo", "Senior Permit Clerk"),
    ("Pradeep", "Gupta", "bgi", "oao", "Chief Auditor, Office of Adhesive Oversight"),
    ("Lee", "Gu", "bpi", "", "Director, Bureau of Provisional Infrastructure"),
    ("Henrietta", "Mueller", "bpi", "sle", "Principal Ledger API Developer"),
    ("Isaiah", "Langer", "bpi", "fdo", "Field Dispatch Coordinator"),
]
FIRST = ["Avery", "Blake", "Casey", "Dana", "Emery", "Finley", "Gale", "Harper", "Indigo",
         "Jules", "Kendall", "Logan", "Morgan", "Noel", "Oakley", "Parker", "Quinn", "Reese",
         "Sage", "Taylor", "Umber", "Vale", "Wren", "Yael", "Zion", "Rowan", "Shay", "Tatum"]
LAST = ["Adhesio", "Bindwell", "Cohesion", "Dispensa", "Ferrule", "Gaffney", "Hookloop",
        "Masking", "Patchett", "Rollins", "Spooler", "Strapton", "Stickley", "Tackett",
        "Velcrow", "Wrapford", "Corewell", "Seamer", "Splicer", "Gummer"]
STAFF_ROLES = {
    ("ocio", "cso"): ["SOC Analyst", "Detection Engineer", "Threat Intel Analyst"],
    ("ocio", "plt"): ["Cloud Engineer", "Endpoint Administrator", "IT Asset Specialist", "Service Desk Technician"],
    ("bgi", "cpe"): ["Software Engineer", "QA Analyst"],
    ("bgi", "rpo"): ["Permit Clerk", "Requisition Specialist"],
    ("bgi", "oao"): ["Auditor"],
    ("bpi", "sle"): ["API Developer", "Ledger Analyst"],
    ("bpi", "fdo"): ["Field Technician", "Dispatch Coordinator"],
}
LOCATIONS = ["HQ Annex B, Floor 2", "HQ Annex B, Floor 3", "Permit Hall, Counter Wing",
             "Provisional Depot 4", "Field Office North", "Data Closet 2B", "Remote / Telework",
             "IT Stockroom (Annex B, B1)"]


def esc(s):
    return "NULL" if s is None else "N'" + str(s).replace("'", "''") + "'"


def d(x):
    return "NULL" if x is None else f"'{x.isoformat()}'"


employees = []  # (id, first, last, email, org, sub_org, title, location)
used = set()
for i, (f, l, org, sub, title) in enumerate(PERSONAS, start=1):
    employees.append((i, f, l, f"{f}.{l}@dcdti.example".lower(), org, sub, title, R.choice(LOCATIONS[:4])))
    used.add((f, l))
for (org, sub), roles in STAFF_ROLES.items():
    for _ in range(6 if org == "ocio" else 5):
        while True:
            f, l = R.choice(FIRST), R.choice(LAST)
            if (f, l) not in used:
                used.add((f, l))
                break
        employees.append((len(employees) + 1, f, l, f"{f}.{l}@dcdti.example".lower(), org, sub,
                          R.choice(roles), R.choice(LOCATIONS[:7])))

# --- assets ---------------------------------------------------------------------
CATALOG = [  # category, tag code, manufacturer, model, cost range, share
    ("Laptop", "LT", "Dell", "Latitude 7450", (1350, 1900), 22),
    ("Laptop", "LT", "Lenovo", "ThinkPad T14 Gen 5", (1250, 1750), 18),
    ("Laptop", "LT", "HP", "EliteBook 840 G11", (1300, 1800), 10),
    ("Desktop", "DT", "Dell", "OptiPlex 7020 Micro", (850, 1150), 10),
    ("Monitor", "MN", "Dell", "P2725H 27in", (240, 320), 25),
    ("Monitor", "MN", "LG", "27BR650B 27in", (230, 290), 10),
    ("Phone", "PH", "Apple", "iPhone 15", (700, 830), 14),
    ("Phone", "PH", "Samsung", "Galaxy S24", (680, 800), 8),
    ("Tablet", "TB", "Apple", "iPad (10th gen)", (420, 560), 6),
    ("Tablet", "TB", "Microsoft", "Surface Go 4", (580, 720), 4),
    ("Printer", "PR", "HP", "LaserJet Pro 4101fdw", (450, 600), 4),
    ("Network", "NW", "Cisco", "Catalyst 9200L-24P", (2400, 3100), 3),
    ("Network", "NW", "Ubiquiti", "U7 Pro Access Point", (180, 220), 5),
    ("Server", "SV", "Dell", "PowerEdge R660", (7800, 11200), 2),
]
weights = [c[5] for c in CATALOG]
assets = []  # id, tag, category, mfr, model, serial, status, purchased, cost, location, hostname, notes
for i in range(1, 201):
    cat, code, mfr, model, (lo, hi), _ = R.choices(CATALOG, weights)[0]
    purchased = TODAY - dt.timedelta(days=R.randint(30, 5 * 365))
    age = (TODAY - purchased).days
    status = R.choices(["In Use", "In Stock", "In Repair", "Retired", "Lost"],
                       [70, 14, 5, 9 if age > 3 * 365 else 2, 2])[0]
    serial = "".join(R.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=10))
    host = f"DCDTI-{code}{i:04d}" if cat in ("Laptop", "Desktop", "Server") else None
    loc = "IT Stockroom (Annex B, B1)" if status == "In Stock" else R.choice(LOCATIONS[:7])
    notes = R.choice([None, None, None, "Asset tag re-applied with fresh tape.", "Docking station issued separately.",
                      "Battery swelling reported; see ticket.", "Ex-loaner pool.", "Encrypted; recovery key in escrow vault."])
    assets.append((i, f"DCDTI-{code}-{i:05d}", cat, mfr, model, serial, status, purchased,
                   round(R.uniform(lo, hi), 2), loc, host, notes))

# --- assignments (~150): current holders of in-use assets plus some history ------
it_staff = [e[0] for e in employees if e[5] == "plt"]
assignments = []
in_use = [a for a in assets if a[6] in ("In Use", "Lost", "In Repair") and a[2] not in ("Network", "Server", "Printer")]
for a in in_use:
    emp = R.choice(employees)[0]
    start = a[7] + dt.timedelta(days=R.randint(1, 20))
    assignments.append((len(assignments) + 1, a[0], emp, start, None, R.choice(it_staff),
                        R.choice([None, None, "Standard issue.", "Hardship telework kit.", "Signed acceptable-use form."])))
for a in R.sample([a for a in assets if a[6] in ("Retired", "In Stock")], 20):
    emp = R.choice(employees)[0]
    start = a[7] + dt.timedelta(days=R.randint(1, 30))
    end = min(TODAY, start + dt.timedelta(days=R.randint(90, 700)))
    assignments.append((len(assignments) + 1, a[0], emp, start, end, R.choice(it_staff), "Returned to stock."))

# --- software licenses (~40) ------------------------------------------------------
PRODUCTS = [  # product, vendor, key alphabet/format
    ("Microsoft 365 E5", "Microsoft", "M"), ("Windows 11 Enterprise", "Microsoft", "M"),
    ("Visio Plan 2", "Microsoft", "M"), ("Project Plan 3", "Microsoft", "M"),
    ("SQL Server 2022 Standard", "Microsoft", "M"), ("Adobe Acrobat Pro", "Adobe", "A"),
    ("Adobe Creative Cloud", "Adobe", "A"), ("AutoCAD LT", "Autodesk", "D"),
    ("Tableau Creator", "Salesforce", "G"), ("Zoom Workplace Business", "Zoom", "G"),
    ("Slack Business+", "Salesforce", "G"), ("JetBrains All Products Pack", "JetBrains", "G"),
    ("Snagit", "TechSmith", "G"), ("SolarWinds Service Desk", "SolarWinds", "G"),
    ("Veeam Backup & Replication", "Veeam", "G"), ("VMware Workstation Pro", "Broadcom", "G"),
    ("ArcGIS Pro", "Esri", "G"), ("DocuSign Business Pro", "DocuSign", "G"),
    ("Smartsheet Business", "Smartsheet", "G"), ("1Password Business", "1Password", "G"),
]


def key(fmt):
    al = "BCDFGHJKMPQRTVWXY2346789"
    if fmt == "M":  # five groups of five
        return "-".join("".join(R.choices(al, k=5)) for _ in range(5))
    if fmt == "A":  # six groups of four digits
        return "-".join("".join(R.choices("0123456789", k=4)) for _ in range(6))
    if fmt == "D":
        return f"{R.randint(100, 999)}-{R.randint(10000000, 99999999)}"
    return "-".join("".join(R.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=4)) for _ in range(4))


licenses = []
cost_centers = ["OCIO-PLT-4100", "OCIO-CSO-4200", "BGI-CPE-5100", "BGI-RPO-5200", "BGI-OAO-5300",
                "BPI-SLE-6100", "BPI-FDO-6200", "DCDTI-OS-1000"]
owners = [e[0] for e in employees if e[0] <= 16]
for i in range(1, 41):
    prod, vendor, fmt = PRODUCTS[(i - 1) % len(PRODUCTS)]
    seats = R.choice([5, 10, 25, 50, 100, 250])
    expires = TODAY + dt.timedelta(days=R.randint(-60, 900))
    licenses.append((i, prod, vendor, key(fmt), seats, R.randint(int(seats * 0.4), seats + (2 if R.random() < .15 else 0)),
                     expires, R.choice(cost_centers), R.choice(owners)))

# --- app users: deliberately weak (unsalted MD5) for the demo -----------------------
USERS = [  # username, password, role, employee
    ("dsiciliani", "Tape4Ever!", "admin", 5),
    ("asset.clerk", "Welcome1", "clerk", None),
    ("pfernandez", "Secretary2026", "viewer", 1),
    ("jlorenz", "PortalLead#1", "viewer", 8),
    ("svc_inventory", "inventory", "clerk", None),
]

# --- notes -----------------------------------------------------------------------
NOTE_TEXT = ["Annual inventory scan confirmed.", "User reports sticky keyboard (literal).",
             "Reimaged after malware alert; ticket closed.", "Loaned to field crew for pothole survey.",
             "Asset sighted in break room, returned to owner.", "Warranty extended through FY28."]

lines = ["-- Generated by scripts/gen-seed.py: do not edit by hand.", "-- All data is fictitious.",
         "SET NOCOUNT ON;", "USE AssetTracker;", "GO"]


def insert(table, cols, rows, chunk=100):
    lines.append(f"SET IDENTITY_INSERT dbo.{table} ON;")
    for k in range(0, len(rows), chunk):
        lines.append(f"INSERT INTO dbo.{table} ({', '.join(cols)}) VALUES")
        lines.append(",\n".join("  (" + ", ".join(r) + ")" for r in rows[k:k + chunk]) + ";")
    lines.append(f"SET IDENTITY_INSERT dbo.{table} OFF;")
    lines.append("GO")


insert("Employees", ["EmployeeId", "FirstName", "LastName", "Email", "Org", "SubOrg", "JobTitle", "Location"],
       [[str(e[0]), esc(e[1]), esc(e[2]), esc(e[3]), esc(e[4]), esc(e[5] or None), esc(e[6]), esc(e[7])] for e in employees])
insert("Assets", ["AssetId", "AssetTag", "Category", "Manufacturer", "Model", "SerialNumber", "Status",
                  "PurchaseDate", "PurchaseCost", "Location", "Hostname", "Notes"],
       [[str(a[0]), esc(a[1]), esc(a[2]), esc(a[3]), esc(a[4]), esc(a[5]), esc(a[6]), d(a[7]), f"{a[8]:.2f}",
         esc(a[9]), esc(a[10]), esc(a[11])] for a in assets])
insert("Assignments", ["AssignmentId", "AssetId", "EmployeeId", "AssignedOn", "ReturnedOn", "AssignedBy", "Notes"],
       [[str(x[0]), str(x[1]), str(x[2]), d(x[3]), d(x[4]), str(x[5]), esc(x[6])] for x in assignments])
insert("SoftwareLicenses", ["LicenseId", "Product", "Vendor", "LicenseKey", "Seats", "SeatsUsed", "ExpiresOn",
                            "CostCenter", "OwnerEmployeeId"],
       [[str(x[0]), esc(x[1]), esc(x[2]), esc(x[3]), str(x[4]), str(x[5]), d(x[6]), esc(x[7]), str(x[8])] for x in licenses])
insert("AppUsers", ["UserId", "Username", "PasswordHash", "Role", "EmployeeId"],
       [[str(i), esc(u), esc(hashlib.md5(p.encode()).hexdigest()), esc(r), str(e) if e else "NULL"]
        for i, (u, p, r, e) in enumerate(USERS, start=1)])
notes = []
for a in R.sample(assets, 25):
    notes.append([str(len(notes) + 1), str(a[0]), esc(R.choice(["dsiciliani", "asset.clerk", "svc_inventory"])),
                  esc(R.choice(NOTE_TEXT)), f"'{(TODAY - dt.timedelta(days=R.randint(1, 400))).isoformat()}T10:00:00'"])
insert("AssetNotes", ["NoteId", "AssetId", "Author", "Body", "CreatedOn"], notes)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{OUT.name}: {len(employees)} employees, {len(assets)} assets, {len(assignments)} assignments, "
      f"{len(licenses)} licenses, {len(USERS)} app users, {len(notes)} notes")
