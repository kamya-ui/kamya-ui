import base64
import datetime
import html
import json
import os
import urllib.request

USERNAME = "kamya-ui"
BIRTHDATE = datetime.date(2007, 8, 10)
ROOM_IMAGE_PATH = "assets/retro-room.png"
OUTPUT_SVG_PATH = "assets/profile-card.svg"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")


def calc_uptime(born: datetime.date) -> str:
    today = datetime.date.today()
    years = today.year - born.year
    months = today.month - born.month
    days = today.day - born.day
    if days < 0:
        months -= 1
    if months < 0:
        years -= 1
        months += 12
    return f"{years} years, {months} months (Born 10 Aug 2007)"


def get_image_data_uri(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    ext = path.lower().split(".")[-1]
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64,{encoded}"


def fetch_weather() -> str:
    try:
        url = "https://wttr.in/Kolkata?format=%t+%C"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8").strip()
            return raw.replace("+", "")
    except Exception:
        return "24°C (Partly Cloudy)"


def github_get(url: str):
    headers = {
        "User-Agent": f"{USERNAME}-readme-generator",
        "Accept": "application/vnd.github+json",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_stats():
    stars = 0
    repos_count = 0
    followers = 0
    last_commit_msg = "feat: update cozy retro room"
    last_commit_time = "recently"

    try:
        user = github_get(f"https://api.github.com/users/{USERNAME}")
        repos_count = user.get("public_repos", 0)
        followers = user.get("followers", 0)

        repos = github_get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
        )
        stars = sum(r.get("stargazers_count", 0) for r in repos)

        events = github_get(f"https://api.github.com/users/{USERNAME}/events/public")
        for ev in events:
            if ev.get("type") == "PushEvent":
                commits = ev.get("payload", {}).get("commits", [])
                if commits:
                    msg = commits[-1].get("message", "").splitlines()[0]
                    last_commit_msg = (msg[:28] + "...") if len(msg) > 31 else msg
                created = ev.get("created_at", "")
                if created:
                    dt = datetime.datetime.fromisoformat(created.replace("Z", "+00:00"))
                    diff = datetime.datetime.now(datetime.timezone.utc) - dt
                    hrs = int(diff.total_seconds() // 3600)
                    if hrs < 1:
                        last_commit_time = f"{max(1, int(diff.total_seconds() // 60))}m ago"
                    elif hrs < 24:
                        last_commit_time = f"{hrs}h ago"
                    else:
                        last_commit_time = f"{diff.days}d ago"
                break
    except Exception:
        pass

    return {
        "repos": repos_count,
        "followers": followers,
        "stars": stars,
        "last_commit_msg": last_commit_msg,
        "last_commit_time": last_commit_time,
    }


def build_svg(uptime: str, weather: str, stats: dict, room_uri: str) -> str:
    esc = html.escape
    room_element = (
        f'<image href="{room_uri}" x="18" y="54" width="490" height="330" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#room-clip)" />'
        if room_uri
        else (
            '<rect x="18" y="54" width="490" height="330" rx="10" fill="#1b1e2b" />'
            '<text x="263" y="218" fill="#8b95a7" font-family="monospace" '
            'font-size="14" text-anchor="middle">Add assets/retro-room.png</text>'
        )
    )

    # Mini contribution bar blocks (visual retro accent)
    contrib_blocks = []
    colors = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    pattern = [
        [1, 2, 3, 2, 4, 1, 2, 3, 4, 2, 3, 1],
        [2, 3, 1, 4, 2, 3, 1, 2, 3, 4, 2, 3],
    ]
    for r, row in enumerate(pattern):
        for c, level in enumerate(row):
            bx = 356 + c * 11.5
            by = 402 + r * 11.5
            contrib_blocks.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="8.5" height="8.5" rx="2" fill="{colors[level]}" />'
            )
    contrib_svg = "\n      ".join(contrib_blocks)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="530" viewBox="0 0 1100 530" fill="none">
  <defs>
    <clipPath id="room-clip">
      <rect x="18" y="54" width="490" height="330" rx="10" />
    </clipPath>
    <linearGradient id="bg-grad" x1="0" y1="0" x2="1100" y2="530" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#141821" />
      <stop offset="100%" stop-color="#10131a" />
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }}
      .label {{ fill: #6ee7b7; font-size: 13.5px; font-weight: 600; }}
      .val {{ fill: #e6edf3; font-size: 13.5px; }}
      .muted {{ fill: #9aa5b1; font-size: 12px; }}
    </style>
  </defs>

  <!-- Main Window Frame -->
  <rect x="1" y="1" width="1098" height="466" rx="14" fill="url(#bg-grad)" stroke="#30363d" stroke-width="1.5" />

  <!-- Title Bar -->
  <path d="M1 15C1 7.26801 7.26801 1 15 1H1085C1092.73 1 1099 7.26801 1099 15V40H1V15Z" fill="#1c212b" />
  <line x1="1" y1="40" x2="1099" y2="40" stroke="#30363d" stroke-width="1" />
  <circle cx="24" cy="20" r="6" fill="#ff5f56" />
  <circle cx="44" cy="20" r="6" fill="#ffbd2e" />
  <circle cx="64" cy="20" r="6" fill="#27c93f" />
  <text x="84" y="24" class="mono muted">README.md</text>
  <text x="550" y="24" class="mono" fill="#c9d1d9" font-size="13" text-anchor="middle">kamya@github:~</text>

  <!-- Left Panel: Cozy Retro Room -->
  <rect x="17" y="53" width="492" height="332" rx="11" fill="#0d1117" stroke="#30363d" stroke-width="1.2" />
  {room_element}

  <!-- Left Bottom Live Strip -->
  <rect x="18" y="394" width="490" height="56" rx="8" fill="#181c26" stroke="#2d333b" stroke-width="1" />
  <text x="32" y="416" class="mono" fill="#e6edf3" font-size="12">Kolkata, India · {esc(weather)}</text>
  <text x="32" y="436" class="mono muted">Last Commit: <tspan fill="#cbd5e1">{esc(stats['last_commit_msg'])}</tspan> · {esc(stats['last_commit_time'])}</text>
  <line x1="342" y1="404" x2="342" y2="442" stroke="#2d333b" stroke-width="1" />
  {contrib_svg}
  <text x="356" y="440" class="mono" fill="#8b949e" font-size="10.5">Active on GitHub</text>

  <!-- Divider -->
  <line x1="526" y1="54" x2="526" y2="450" stroke="#2d333b" stroke-width="1" />

  <!-- Right Panel: Retro Terminal -->
  <text x="546" y="80" class="mono" fill="#3fb950" font-size="14" font-weight="700">kamya@github:~$</text>
  <text x="684" y="80" class="mono" fill="#e6edf3" font-size="14">neofetch --profile</text>

  <!-- Online Badge -->
  <rect x="996" y="64" width="84" height="24" rx="5" fill="#12261e" stroke="#2ea043" stroke-width="1" />
  <circle cx="1010" cy="76" r="3.5" fill="#3fb950" />
  <text x="1021" y="80" class="mono" fill="#3fb950" font-size="11.5" font-weight="700">ONLINE</text>

  <!-- System Specs -->
  <g transform="translate(546, 114)">
    <text x="0" y="0" class="mono label">Name:</text>
    <text x="150" y="0" class="mono val">Kamya Bhawsinghka</text>

    <text x="0" y="26" class="mono label">Uptime:</text>
    <text x="150" y="26" class="mono val">{esc(uptime)}</text>

    <text x="0" y="52" class="mono label">Host:</text>
    <text x="150" y="52" class="mono val">Kolkata, West Bengal, India</text>

    <text x="0" y="78" class="mono label">Kernel:</text>
    <text x="150" y="78" class="mono val">Full Stack Developer &amp; Designer</text>

    <text x="0" y="104" class="mono label">IDE:</text>
    <text x="150" y="104" class="mono val">Cursor | VS Code</text>

    <text x="0" y="130" class="mono label">Hobbies:</text>
    <text x="150" y="130" class="mono val">Frontend, Web3, UI/UX, Backend, Cybersecurity</text>

    <text x="0" y="156" class="mono label">Languages (Prog):</text>
    <text x="150" y="156" class="mono val">TypeScript, JavaScript, Python, Solidity,</text>
    <text x="150" y="176" class="mono val">Java, C, C++, C#, Go</text>

    <text x="0" y="202" class="mono label">Data/Query:</text>
    <text x="150" y="202" class="mono val">HTML, CSS, JSON, SQL, GraphQL</text>

    <text x="0" y="228" class="mono label">Spoken:</text>
    <text x="150" y="228" class="mono val">Hindi, English, Bengali</text>

    <text x="0" y="254" class="mono label">Stack (Frontend):</text>
    <text x="150" y="254" class="mono val">Next.js, TypeScript, Tailwind CSS, React</text>

    <text x="0" y="280" class="mono label">Stack (Backend):</text>
    <text x="150" y="280" class="mono val">Node.js, PostgreSQL, MongoDB, Docker</text>
  </g>

  <!-- Terminal Contact Pills -->
  <g transform="translate(546, 412)">
    <rect x="0" y="0" width="234" height="32" rx="6" fill="#1c212b" stroke="#30363d" />
    <text x="12" y="20" class="mono" fill="#e6edf3" font-size="12">bhawsinghkakamya@gmail.com</text>

    <rect x="244" y="0" width="96" height="32" rx="6" fill="#1c212b" stroke="#30363d" />
    <text x="292" y="20" class="mono" fill="#e6edf3" font-size="12" text-anchor="middle">LinkedIn</text>

    <rect x="350" y="0" width="92" height="32" rx="6" fill="#1c212b" stroke="#30363d" />
    <text x="396" y="20" class="mono" fill="#e6edf3" font-size="12" text-anchor="middle">GitHub</text>

    <rect x="452" y="0" width="84" height="32" rx="6" fill="#1c212b" stroke="#30363d" />
    <text x="494" y="20" class="mono" fill="#e6edf3" font-size="12" text-anchor="middle">Telegram</text>
  </g>

  <!-- Bottom Stats Pill -->
  <rect x="255" y="484" width="590" height="36" rx="8" fill="#141821" stroke="#30363d" stroke-width="1.2" />
  <text x="550" y="507" class="mono" fill="#c9d1d9" font-size="12.5" text-anchor="middle">
    [ Repos: {stats['repos']} ]  ·  [ Followers: {stats['followers']} ]  ·  [ Stars: {stats['stars']} ]  ·  [ Kolkata, IN ]
  </text>
</svg>
"""


def main():
    os.makedirs(os.path.dirname(OUTPUT_SVG_PATH), exist_ok=True)
    uptime = calc_uptime(BIRTHDATE)
    weather = fetch_weather()
    stats = fetch_github_stats()
    room_uri = get_image_data_uri(ROOM_IMAGE_PATH)
    svg = build_svg(uptime, weather, stats, room_uri)
    with open(OUTPUT_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()