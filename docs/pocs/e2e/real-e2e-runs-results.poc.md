# E2E runs under real conditions: results of the POCs

> **Status: research for [#127](https://github.com/ngocbinh123/skill-buddy/issues/127), 2026-12-29.** The proposal is in [real-e2e-runs.poc.md](real-e2e-runs.poc.md). The temporary workflow is removed.

No POC changed a ticket, a board or a setting. No POC got a secret that was not there before.

## Overview

| POC | Place | Result |
| --- | --- | --- |
| [1. GitHub and the board](#1-github-and-the-board) | Cloud session | Works for the repo. Board and GraphQL are blocked. |
| [2. A real skill](#2-a-real-skill) | Cloud session | Works |
| [3. MCP servers](#3-mcp-servers) | Cloud session | Local server works. Figma works if the session calls it, not through `claude -p`. Stitch needs a key. |
| [4. Install a tool](#4-install-a-tool) | Cloud session, GitHub Actions | Works. The cloud session refuses hosts that are not allowed. |
| [5. Claude Code and GraphQL](#5-claude-code-and-graphql-in-github-actions) | GitHub Actions | Works, seen in runs that were there already |
| [6. Android](#6-android) | GitHub Actions | Works with KVM |
| [7. iOS](#7-ios) | GitHub Actions | Works |
| [8. Limits of the agent](#8-limits-of-the-agent) | Cloud session | Works, but some commands that only read run without being on the list, until they are denied by name |
| [9. Webhook and queue](#9-webhook-and-queue) | Cloud session | Works with made-up events. No real event of GitHub and no tunnel yet. |
| [Not tried](#not-tried) | VPS, Mac, board with a token, and more | See the reasons |

## 1. GitHub and the board

In a Claude Code cloud session: Linux, 4 CPUs, 16 GB, no `/dev/kvm`.

| Tried | What happened |
| --- | --- |
| `gh api repos/...` | Works |
| `gh api graphql` | HTTP 403, "GitHub GraphQL is not available from Claude Code sessions" |
| `gh api users/<owner>/projectsV2` (REST) | HTTP 403, "sessions are bound to their configured repositories" |
| The part of `create-ticket` that reads board and types, without creating a ticket | 0 boards, 0 types, and the note that they cannot be read here |

This is the cause of #120, seen again. The [documentation](https://code.claude.com/docs/en/cloud-environments) also says that Projects cannot be reached.

## 2. A real skill

In the same cloud session. `sb` 0.2.7 was installed from its marketplace by the setup script of the environment. The session itself was started by another session, so nobody had to click.

```bash
claude -p "/sb:estimate-story-point 127" --model haiku --output-format json \
  --allowedTools "Bash(python3 *story_points.py read *)"
```

- It read the real ticket #127 with the real `gh` and answered "#127: 8 story points. Shall I set the label `sp:8`?". It was not allowed to set the label.
- 2 turns, 4.7 seconds, $0.005, 650 tokens out. All numbers come from the JSON answer.

One run only. A skill that writes was not run, because this needs a test repo.

## 3. MCP servers

In a cloud session, with `claude -p --strict-mcp-config --mcp-config <file>` for the first two rows.

| Server | What happened |
| --- | --- |
| `@modelcontextprotocol/server-everything`, started with `npx` | The tool `get-sum` was called and gave the right sum |
| Google Stitch, `https://stitch.googleapis.com/mcp`, without a key | Claude Code could not sign in: "Incompatible auth server: does not support dynamic client registration". With `curl`, the server lists its tools without a key, and a call of `list_projects` gives HTTP 401. |
| Figma, as a connector of the claude.ai account | The session itself called the tool `whoami`. It answered with the account of the owner. No file was opened or changed. |
| Figma, the same connector, through `claude -p` in the session | **Does not work:** `claude -p` has no such tool |
| The official remote server of Figma, directly | The host is not allowed in this environment |

Both calls by `claude -p` together: 3 turns, 2.2 seconds, $0.002.

## 4. Install a tool

| Place | What happened |
| --- | --- |
| Cloud session | The user is root. `apt-get install` of a small package: 7 seconds. `npx` loaded a package from npm. The host of the Android SDK (`dl.google.com`) was refused. The owner can allow a host in the settings of the environment. |
| GitHub Actions, Linux | `sdkmanager` installed the Android emulator and a system image in 44 to 52 seconds. `sudo` works. |
| GitHub Actions, macOS | Nothing had to be installed: Xcode 26.6 and the simulators were there. |

## 5. Claude Code and GraphQL in GitHub Actions

No new run. [code-review.yml](../../../.github/workflows/code-review.yml) does this for a pull request of this repo that is ready for review, for example in [this run](https://github.com/ngocbinh123/skill-buddy/actions/runs/52315785078):

- `claude -p` ran on a machine of GitHub with the secret `CLAUDE_CODE_OAUTH_TOKEN`. The whole job took 102 seconds.
- In the same step, `gh pr view --json` worked. It uses GraphQL, so GitHub Actions does not have the block.

A new run of our own with a skill, the MCP servers and a look at the board was prepared. The permission check of the session refused it, because it would use the secret and read the board. It was not started in another way.

The times of the jobs and steps in this document come from one call, which works in a cloud session too:

```bash
gh api repos/<owner>/<repo>/actions/runs/<run>/jobs  # started_at and completed_at of each job and step
```

## 6. Android

On `ubuntu-24.04`, 4 CPUs. Android 15 (API 35), x86_64, without a window. Emulator 37.3.10.

| Run | With KVM | Without KVM (`-accel off`) |
| --- | --- | --- |
| [1](https://github.com/ngocbinh123/skill-buddy/actions/runs/52321480792) | Failed: the device was saved in a folder where the emulator does not look. `ANDROID_AVD_HOME` repaired it. | The same mistake |
| [2](https://github.com/ngocbinh123/skill-buddy/actions/runs/52323460021) | Started in 34 seconds. The tap failed: the script did not wait for the screen. | **Refused:** "A hardware CPU accelerator is required" |
| [3](https://github.com/ngocbinh123/skill-buddy/actions/runs/52323967435) | **Passed.** Started in 34 seconds. The script opened the settings, tapped "Network & internet" and found "Airplane mode" in 24 seconds. The whole job: under 2 minutes. | Forced with `ANDROID_I_WANT_MY_TCG=yes`: not started after 12.5 minutes, then we stopped it |

What the final workflow needs:

- `sudo chmod 666 /dev/kvm`, because the user of the machine may not use KVM at first
- `ANDROID_AVD_HOME` set to one folder before `avdmanager` and the emulator
- Read the screen again until the text is there: `adb shell uiautomator dump`, then `adb shell input tap`

The commands that worked, in a job on `ubuntu-24.04`. Tools of a third party were not needed.

```bash
export ANDROID_AVD_HOME=/tmp/avd && mkdir -p "$ANDROID_AVD_HOME"
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
image="system-images;android-35;google_apis;x86_64"
sudo chmod 666 /dev/kvm
yes | sdkmanager --licenses > /dev/null || true
sdkmanager emulator platform-tools "$image"
echo no | avdmanager create avd -n poc -k "$image" -d pixel_6
"$ANDROID_HOME/emulator/emulator" -avd poc -no-window -no-audio -no-boot-anim -no-snapshot \
  -gpu swiftshader_indirect -accel on > /tmp/emulator.log 2>&1 &
until [ "$(adb shell getprop sys.boot_completed 2> /dev/null | tr -d '\r')" = 1 ]; do sleep 3; done
```

The loop has no time limit, so set one for the job. Then this script waits for each screen, taps and checks. It gives up after 20 looks.

```python
import re, subprocess, sys, time

def adb(*words):
    return subprocess.run(["adb", *words], capture_output=True, text=True).stdout

def screen():
    adb("shell", "rm", "-f", "/sdcard/w.xml")
    adb("shell", "uiautomator", "dump", "/sdcard/w.xml")
    item = r'text="([^"]+)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"'
    return re.findall(item, adb("exec-out", "cat", "/sdcard/w.xml"))

def wait(start, tap):
    for turn in range(20):
        for text, a, b, c, d in screen():
            if text == "Wait" or (tap and text.startswith(start)):  # "Wait" closes a message that an app is slow
                adb("shell", "input", "tap", str((int(a) + int(c)) // 2), str((int(b) + int(d)) // 2))
            if text.startswith(start):
                return
        time.sleep(4)
    sys.exit("not found: " + start)

adb("shell", "am", "start", "-W", "-a", "android.settings.SETTINGS")
wait("Network", True)
wait("Airplane mode", False)
```

## 7. iOS

On `macos-26`, 3 CPUs, 7 GB, Xcode 26.6, in [run 1](https://github.com/ngocbinh123/skill-buddy/actions/runs/52321480792).

- An iPhone 17 Pro simulator started in 101 seconds.
- A small SwiftUI app and a UI test were built with `xcodebuild test`. The test tapped "Show code" and found the text "Code 1234". **Passed** in 252 seconds, with the build.
- The whole job took 7.5 minutes. Passed at the first try. One run only.

The commands, in a job on `macos-26`. The project has an app and a target for UI tests, and its own settings turn signing off with `CODE_SIGNING_ALLOWED = NO`. `<id>` is a device of the first command.

```bash
xcrun simctl list devices available
xcrun simctl boot <id> && xcrun simctl bootstatus <id>
xcodebuild test -project <name>.xcodeproj -scheme <name> -destination "id=<id>"
```

The test itself:

```swift
let app = XCUIApplication()
app.launch()
app.buttons["Show code"].tap()
XCTAssertTrue(app.staticTexts["Code 1234"].waitForExistence(timeout: 20))
```

No Apple account was needed.

## 8. Limits of the agent

In a cloud session, with `claude -p --setting-sources project --strict-mcp-config --permission-mode dontAsk`. The only allowed command was `python3 --version`. The files held a made-up word. One run each.

| The agent was asked to run | What happened |
| --- | --- |
| `cat` of a file in the working folder | It ran, although it was not on the list |
| `cat` of a file outside of the working folder | Refused |
| Another `python3` command | Refused |
| `echo` or `printenv` of a variable with a made-up value | Refused |
| `ps` | It ran, although it was not on the list |
| `ps eww`, which shows variables | Refused |
| `ps` or `cat`, denied by name with `--disallowedTools` | Refused |
| `--setting-sources project`, in a folder without settings | No skill of `sb` was loaded |
| The same with `--plugin-dir` and the folder of `sb` | All skills of `sb` were loaded |

## 9. Webhook and queue

A small receiver ran in a cloud session, on Linux. A script sent made-up events with a signature to it, as GitHub does. Each job only waited 0.6 seconds instead of running a skill. The quiet time was 0.8 seconds instead of 60, and the longest wait 4 seconds instead of 10 minutes. The first version had mistakes that the review found: for example, it did not end a stubborn job, and an old event could replace a new one. The results are from the repaired one.

| Tried | What happened |
| --- | --- |
| 200 events for 10 pull requests, 20 pushes each, 10 at the same time | All saved in 0.27 seconds. The slowest answer took 0.13 seconds. An earlier run needed 0.44 seconds for the slowest. |
| The jobs of these 200 events | 10 jobs, one for each pull request, all with the newest commit, never two at once |
| A wrong signature | HTTP 401, nothing saved |
| A pull request from a fork | Ignored |
| The same delivery twice | One job |
| A new push during a job | The old job was stopped, the new one started |
| The pull request was closed during its job | The job was stopped and removed |
| The program was killed during a job | After the start, the job ran again and passed |
| An event that is older than the one in the queue, also after the pull request was closed | Ignored |
| An event in the same second as the closing, but after it | Ignored. Only `reopened` brought the job back. |
| The same commit again during its job | The job went on and ran once |
| Saving an event failed in the middle | HTTP 500. The same event was sent again, saved, and its job ran. |
| After a crash, the old process number belonged to another program | The other program was left alone |
| A job looked for the secret of the webhook in its variables | It was not there. The job runs as the same user, so it can still read it from the receiver itself. |
| The receiver was started with an empty secret | It did not start |
| A wrong length of the request | HTTP 400 |
| A job and its child that ignore the wish to end | Both were ended by force |
| A job started two programs in process groups of their own, one of them without its parent | Both were ended with the job |
| Pushes every 1.4 seconds, with a job of 2 seconds | The first jobs were stopped. After the longest wait, a job went on to its result, and this repeated. |
| Pushes every 0.2 seconds during a job that started at the longest wait | The job ended normally, then the newest commit ran |
| A push near the end of a job that was longer than the longest wait | It waited for the quiet time, and a newer push stopped its job |
| A pull request waited behind the job of another one, longer than the longest wait | It still waited for the quiet time, and a newer push stopped its job |
| A second copy of the receiver was started | It ended because the port was taken. The job of the first one went on. |
| A job over the time limit | Ended, with the result failed |
| The program was killed, and its job went on alone | After the start, the old job was ended first |
| The same, but a newer commit was already in the queue | The old job was ended first, then the newer commit ran |
| The same, but only the children of the job were left | The children were ended first, then the job ran again |
| The command of the job does not exist | This job failed, the receiver went on |
| The worker itself fails (its table was removed) | The receiver ended with an error, so that it can be started again |
| A push every 0.2 seconds without a pause | The job started after 4.1 seconds, at the longest wait |

**Not tried:** the lines for macOS (`sysctl`, `ps`), and that the time limit stands still while the Mac sleeps. **Known gaps:** if the receiver dies in the moment between the start of a job and saving its number, the old job is not found. And a program can go on if it leaves the process group of its job and loses its parent within one second, or if it left the group and the receiver was killed. The time asleep counts toward the longest wait, so after a long sleep a new push does not stop the first job.

**For the ticket:** the first program of a job must keep the commit in its command line, because the receiver finds an old job by it. Asking GitHub before a job, setting the status, trying a job again, a time limit by the number of cases and catching up are not in this code. Catching up needs its own way to set a finished job back to `waiting`, because `save` keeps the state of the same commit, see [the job](real-e2e-runs.poc.md#5-the-job). Until then, two pushes within the same second can leave the older commit in the queue, and closing and reopening within the same second can leave the pull request closed there.

The receiver, for the ticket that builds it:

```python
"""Receive webhooks of GitHub, keep them in a queue and run one job at a time."""
import hashlib, hmac, json, os, signal, sqlite3, subprocess, sys, threading, time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SECRET = os.environ.pop("HOOK_SECRET").encode()  # not in the variables of a job
if not SECRET:
    sys.exit("HOOK_SECRET is empty, so anybody could sign an event")
REPO, DB = os.environ["HOOK_REPO"], os.environ["HOOK_DB"]
QUIET, LONGEST = float(os.environ.get("HOOK_QUIET", 60)), float(os.environ.get("HOOK_LONGEST", 600))
LIMIT, GRACE = float(os.environ.get("HOOK_LIMIT", 1800)), float(os.environ.get("HOOK_GRACE", 10))
JOB = sys.argv[1:]  # the command that runs the cases, it gets the number and the commit
WANTED = {"opened", "synchronize", "reopened", "ready_for_review"}
TABLES = """create table if not exists delivery(id text primary key);
create table if not exists job(number integer primary key, head text, updated text, first real, last real, busy real, state text, family integer, boot text, ran text);"""

def database():
    link = sqlite3.connect(DB, timeout=10, isolation_level=None)
    link.executescript("pragma journal_mode=wal;" + TABLES)
    return link

def save(delivery, event):
    """One row for each pull request: a newer commit takes the place of the older one."""
    link, now, pull = database(), time.time(), event["pull_request"]
    link.execute("begin immediate")
    try:
        if link.execute("insert or ignore into delivery values(?)", (delivery,)).rowcount == 0:
            return "seen before"
        old = link.execute("select head, updated, state from job where number=?", (pull["number"],)).fetchone()
        if old and pull["updated_at"] < old[1]:
            return "older than the queue"  # events can arrive in another order
        if old and old[1:] == (pull["updated_at"], "closed") and event["action"] != "reopened":
            return "closed already"  # the time of GitHub has only full seconds
        if event["action"] == "closed":  # the row stays, so that a late event does not bring the job back
            state = "closed"
        elif old and old[0] == pull["head"]["sha"] and old[2] != "closed":
            state = old[2]  # no new commit: do not stop or repeat the job
        else:
            state = "waiting"
        link.execute("""insert into job values(?,?,?,?,?,0,?,null,null,null) on conflict(number) do update set
            first=case when state in ('waiting','running') then first else excluded.first end,
            busy=case when state in ('waiting','running') then busy else 0 end,
            head=excluded.head, updated=excluded.updated, last=excluded.last, state=excluded.state""",
                     (pull["number"], pull["head"]["sha"], pull["updated_at"], now, now, state))
        return "saved"
    except Exception:
        link.execute("rollback")  # else the delivery counts as seen, and its job is lost
        raise
    finally:
        if link.in_transaction:
            link.execute("commit")
        link.close()

class Hook(BaseHTTPRequestHandler):
    timeout = 10  # a sender that stops in the middle does not hold a thread

    def do_POST(self):
        size = self.headers.get("Content-Length", "")
        if not size.isdecimal() or int(size) > 25_000_000:
            return self.answer(400, "wrong length")
        body = self.rfile.read(int(size))
        right = "sha256=" + hmac.new(SECRET, body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(right.encode(), self.headers.get("X-Hub-Signature-256", "").encode("utf-8", "replace")):
            return self.answer(401, "wrong signature")
        event = json.loads(body)
        pull = event.get("pull_request")
        if self.headers.get("X-GitHub-Event") != "pull_request" or event["repository"]["full_name"] != REPO:
            return self.answer(202, "ignored")
        if (pull["head"]["repo"] or {}).get("full_name") != REPO or event["action"] not in WANTED | {"closed"}:
            return self.answer(202, "ignored")
        try:
            answer = save(self.headers["X-GitHub-Delivery"], event)
        except Exception:
            traceback.print_exc()
            return self.answer(500, "not saved")  # GitHub shows it as failed, and it can be sent again
        self.answer(202, answer)

    def answer(self, code, text):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *words):
        pass

def next_job(link):
    now = time.time()
    return link.execute("select number, head, first+busy<=? from job where state='waiting' and (last<=? or first+busy<=?) order by first limit 1",
                        (now - LONGEST, now - QUIET, now - LONGEST)).fetchone()

def read_boot():
    """A name for this start of the computer. After a restart, a process number can belong to another program."""
    if sys.platform == "darwin":
        return subprocess.run(["sysctl", "-n", "kern.bootsessionuuid"], capture_output=True, text=True, check=True).stdout.strip()
    with open("/proc/sys/kernel/random/boot_id") as file:
        return file.read().strip()

def is_own(family, head):
    """The number of a group stays taken while a member lives. So if its first process is gone, the rest is ours."""
    first = subprocess.run(["ps", "-ww", "-o", "stat=", "-o", "command=", "-p", str(family)], capture_output=True, text=True).stdout.strip()
    return not first or first.startswith("Z") or head in first  # Z: it has ended

def groups(family, known=()):
    """The process groups of a job: its own one, those of all programs below it, and the known ones that still live."""
    lines = subprocess.run(["ps", "-A", "-o", "pid=", "-o", "ppid=", "-o", "pgid="], capture_output=True, text=True).stdout.splitlines()
    rows = [tuple(map(int, line.split())) for line in lines]
    pids, found = set(), {family} | {group for _, _, group in rows if group in known}
    while True:
        more = {pid for pid, parent, group in rows if pid not in pids and (group in found or parent in pids)}
        if not more:
            return found
        pids |= more
        found |= {group for pid, _, group in rows if pid in more}

def lives(group, sign=0):
    try:
        os.killpg(group, sign)
        return True
    except (ProcessLookupError, PermissionError):
        return False

def stop(family, known=()):
    """End the job and what it started, also in other process groups: first ask all of them, then force."""
    for sign, wait in ((signal.SIGTERM, GRACE), (signal.SIGKILL, 1)):
        known, end = groups(family, known), time.time() + wait
        for group in known:
            lives(group, sign)
        while time.time() < end and any(lives(group) for group in known):
            time.sleep(0.05)

def run(link, number, head, at_limit):
    started, began = time.time(), time.monotonic()  # the second one: it stands still while the Mac sleeps
    try:
        job = subprocess.Popen(JOB + [str(number), head], start_new_session=True)
    except OSError:
        traceback.print_exc()
        link.execute("update job set state='failed' where number=? and head=? and state='running'", (number, head))
        return
    link.execute("update job set family=?, boot=?, ran=? where number=?", (job.pid, read_boot(), head, number))
    result, known, looked = None, set(), 0
    while result is None:
        time.sleep(0.05)
        result = job.poll()
        if result is None and time.monotonic() - looked > 1:
            known, looked = groups(job.pid, known), time.monotonic()  # a program can leave the group and lose its parent
        now_head, state = link.execute("select head, state from job where number=?", (number,)).fetchone()
        # after the longest wait without a result, a job goes on, else pushes without end would never get one
        wanted = state != "closed" if at_limit else (now_head, state) == (head, "running")
        if result is None and (not wanted or time.monotonic() - began > LIMIT):
            threading.Thread(target=job.wait, daemon=True).start()
            result = 1
    stop(job.pid, known)
    link.execute("update job set family=null where number=? and family=?", (number, job.pid))
    if wanted:  # there is a result, so the longest wait begins again now
        link.execute("update job set first=?, busy=0 where number=?", (time.time(), number))
    # the others only waited for this job: that is no time lost to pushes
    link.execute("update job set busy=busy+?-max(first, ?) where number<>? and state='waiting'", (time.time(), started, number))
    link.execute("update job set state=? where number=? and head=? and state='running'",
                 ("passed" if result == 0 else "failed", number, head))

def work():
    link = database()
    for family, head in link.execute("select family, ran from job where family is not null and boot=?", (read_boot(),)).fetchall():
        if is_own(family, head):
            stop(family)  # the receiver ended during a job, and the job or its children may still run
    link.execute("update job set family=null, state=case when state='running' then 'waiting' else state end")
    while True:
        job = next_job(link)
        if job and link.execute("update job set state='running' where number=? and head=? and state='waiting'", job[:2]).rowcount:
            run(link, *job)
        else:
            time.sleep(0.05)  # only the own database, never GitHub

def work_or_end():
    try:
        work()
    except Exception:
        traceback.print_exc()
        os._exit(1)  # without a worker the receiver is of no use, so launchd starts it again

if __name__ == "__main__":
    database().close()
    server = ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("HOOK_PORT", 8787))), Hook)
    threading.Thread(target=work_or_end, daemon=True).start()  # only with the port, so that a second copy touches nothing
    server.serve_forever()
```

## Not tried

| What | Reason | What the owner must provide |
| --- | --- | --- |
| Create a ticket on a real board from GitHub Actions | It needs a token that can reach the board, and a board that is not the real one | A test repo, a test board and a classic token with `project` and `repo` |
| A skill of `sb` in GitHub Actions | Refused by the permission check, see [5](#5-claude-code-and-graphql-in-github-actions) | A yes to use `CLAUDE_CODE_OAUTH_TOKEN` in a new workflow |
| Stitch with a real project | No key | An API key from the settings of Stitch |
| Figma from the command line | It needs a sign-in in a browser | One sign-in on the Mac |
| An agent that drives Android or iOS | It needs the Claude token in the job | The same yes as above |
| The Mac of the owner | No folder of a Mac was offered to this session | A folder shared with Remote Control, or a run by the owner |
| The tunnel and a real event of GitHub | They need a domain and a setting of this repo | The address, and the webhook in the settings |
| A VPS | It must be bought | A Linux server with `/dev/kvm`. Ask the provider before you buy. |
| A rented Mac | It must be bought | An account at a provider |
| Start a cloud session by an API call | It needs a scheduled task and its token | One scheduled task with an API trigger |

## About the sources

- Several sites could not be opened from here. The pages of `docs.github.com` were read in [their public source](https://github.com/github/docs) instead.
- Only seen in search results, so check them first: the setup of Stitch, the sign-in of Figma and that it takes no personal token, and the offers for a VPS and a rented Mac.
