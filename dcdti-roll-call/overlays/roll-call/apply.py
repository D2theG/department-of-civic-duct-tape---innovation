#!/usr/bin/env python3
"""Rebrand the pinned Unguard frontend as Roll Call (DCDTI-STD-001 §8).

    python3 overlays/roll-call/apply.py <unguard-checkout>/src/frontend-nextjs

Copies assets/ over the frontend (same relative paths) and applies the text
edits below. Every edit must match exactly once, so an upstream change that
moves the text fails the build instead of silently leaving "Unguard" on
screen. The upstream checkout itself is never committed here.
"""
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent

NAVY, AMBER, PAPER = "#1E3A5F", "#F2B33D", "#F7F2E6"
TAGLINE = "Every voice, firmly attached."

EDITS = [
    # --- build: base image from AWS's public ECR mirror (Docker Hub rate-limits CodeBuild) ---
    ("Dockerfile", "# syntax=docker.io/docker/dockerfile:1\n", ""),
    ("Dockerfile", "FROM node:18-alpine AS base", "FROM public.ecr.aws/docker/library/node:18-alpine AS base"),

    # --- site identity -------------------------------------------------------------
    ("config/site.ts", "name: 'Unguard',", "name: 'Roll Call',"),
    ("config/site.ts",
     "'An insecure cloud-native microservices demo application. It consists of eight app services, a load generator, and two databases.'",
     f"'Roll Call: the official social feed of the Department of Civic Duct Tape & Innovation. {TAGLINE}'"),
    ("public/manifest.json", '"name": "Unguard"', '"name": "Roll Call (DCDTI)"'),
    ("public/manifest.json", '"shortName": "Unguard"', '"shortName": "Roll Call"'),
    ("public/manifest.json", '"description": "An insecure cloud-native microservices demo application."',
     f'"description": "The official social feed of the Department of Civic Duct Tape & Innovation. {TAGLINE}"'),
    ("public/manifest.json", '"theme_color": "#FFFFFF"', f'"theme_color": "{NAVY}"'),
    ("app/layout.tsx", "<link color='#ea5455'", f"<link color='{NAVY}'"),
    ("app/layout.tsx", "<meta content='#ea5455' name='msapplication-TileColor' />",
     f"<meta content='{NAVY}' name='msapplication-TileColor' />"),
    ("app/layout.tsx", "<meta content='#ffffff' name='theme-color' />", f"<meta content='{NAVY}' name='theme-color' />"),

    # --- palette (bgi-citizen-portal/design/brand: Bureau Navy, Carbon Paper) ---------
    ("tailwind.config.js", "primary: '#4ab973',", f"primary: '{NAVY}',"),
    ("tailwind.config.js", "secondary: '#f3f3f3',", f"secondary: '{PAPER}',"),
    ("components/Navbar/NavigationBar.tsx", "backgroundColor: '#4ab973',", f"backgroundColor: '{NAVY}',"),
    ("components/Navbar/NavigationBar.tsx", "borderRadius: '15px',", f"borderRadius: '15px',\n                borderBottom: '4px solid {AMBER}',"),

    # --- navigation ----------------------------------------------------------------
    ("components/Navbar/NavigationBar.tsx", "alt='Unguard Logo'", "alt='Roll Call'"),
    ("components/Navbar/NavigationBar.tsx", ">Unguard</p>", ">Roll Call</p>"),
    ("components/Navbar/NavigationBar.tsx", "<NavbarBrand className='max-w-36'>", "<NavbarBrand className='max-w-44'>"),
    ("components/Navbar/NavigationBar.tsx", "                        Home\n", "                        Town Square\n"),
    ("components/Navbar/NavigationBar.tsx", "                            Users\n", "                            Constituents\n"),
    ("components/Navbar/NavigationBar.tsx", "                            My Timeline\n", "                            My Roll\n"),
    ("components/Navbar/NavigationBar.tsx", "                            Ad Manager\n", "                            Public Notices Desk\n"),
    ("components/Navbar/NavigationBar.tsx", "                            Login/Register\n", "                            Sign In / Enlist\n"),

    # --- posting ---------------------------------------------------------------------
    ("components/CreatePost.tsx", "Share New Post", "Tear Off a Fresh Strip"),
    ("components/CreatePost.tsx", "label='Your Post'", "label='Your strip'"),
    ("components/CreatePost.tsx", "placeholder='What are you thinking?'", "placeholder=\"What's sticking with you today, citizen?\""),
    ("components/CreatePost.tsx", "<p>Post</p>", "<p>Stick It</p>"),

    ("app/page.tsx", "text-gray-800'>Timeline</h1>", "text-gray-800'>Town Square</h1>"),
    ("app/mytimeline/page.tsx", "text-gray-800'>My Timeline</h1>", "text-gray-800'>My Roll</h1>"),

    # --- sign-in, membership, footer -------------------------------------------------
    ("app/login/page.tsx", "alt='Unguard Logo'", "alt='Roll Call'"),
    ("app/login/page.tsx", "                        Login\n", "                        Sign In\n"),
    ("app/login/page.tsx", "                        Sign Up\n", "                        Enlist\n"),
    ("app/login/page.tsx", "<p>Forgot your password? Not our problem!</p>",
     "<p>Forgot your password? Submit Form DCDTI-404 in triplicate. Processing time: 6 to 8 fiscal years.</p>"),
    ("app/login/page.tsx", "description: 'Welcome back!'", "description: 'Welcome back! Your attendance has been noted.'"),
    ("app/login/page.tsx", "description: 'Welcome to Unguard!'", "description: \"Welcome to Roll Call! You're officially attached.\""),
    ("components/Membership/MembershipSelector.tsx", ">Membership Plans</h1>", ">Civic Adhesion Tiers</h1>"),
    ("components/Footer/Footer.tsx", "<p>Powered by Unguard.</p>",
     "<p>\n                <b>Roll Call</b> is a public service of the Department of Civic Duct Tape &amp; Innovation. "
     f"{TAGLINE}\n            </p>\n"
     "            <p className='text-small'>\n"
     "                Opinions expressed are those of the posters, not the Department. Please keep it civil and keep it sticky.\n"
     "            </p>\n"
     "            <p className='text-small'>\n"
     "                Built on <Link href='https://github.com/dynatrace-oss/unguard'>Unguard</Link> by Dynatrace (Apache 2.0).\n"
     "            </p>"),
    ("app/api/healthz/route.ts", "'Unguard frontend is up and running!'", "'Roll Call frontend is up and running!'"),
]


def main(frontend: pathlib.Path) -> None:
    if not (frontend / "package.json").is_file():
        sys.exit(f"{frontend} does not look like src/frontend-nextjs")
    assets = HERE / "assets"
    n_assets = 0
    for src in sorted(assets.rglob("*")):
        rel = src.relative_to(assets)
        if src.is_dir() or rel.name == "roll-call-mark.svg":
            continue
        dest = frontend / rel
        if not dest.parent.is_dir():
            sys.exit(f"asset target folder missing upstream: {rel.parent}")
        shutil.copyfile(src, dest)
        n_assets += 1

    errors = []
    texts = {}
    for rel, old, new in EDITS:
        path = frontend / rel
        text = texts.get(rel) or path.read_text(encoding="utf-8")
        count = text.count(old)
        if count != 1:
            errors.append(f"{rel}: expected 1 match, found {count}: {old[:60]!r}")
            continue
        texts[rel] = text.replace(old, new)
    if errors:
        sys.exit("overlay does not fit this upstream:\n  " + "\n  ".join(errors))
    for rel, text in texts.items():
        (frontend / rel).write_text(text, encoding="utf-8")
    print(f"Roll Call overlay: {n_assets} assets, {len(EDITS)} edits in {len(texts)} files")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(pathlib.Path(sys.argv[1]).resolve())
