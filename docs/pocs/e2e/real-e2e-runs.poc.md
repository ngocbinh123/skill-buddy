# E2E runs under real conditions: where to run them

> **Status: research for [#127](https://github.com/ngocbinh123/skill-buddy/issues/127), 2026-12-29.** Nothing is built. The project owner decides.

The evals run against a stand-in for `gh`. They passed, and `create-ticket` still failed in a cloud session ([#120](https://github.com/ngocbinh123/skill-buddy/issues/120)). This document says where to run skills, agents, Android, iOS and MCP servers for real.

How to read a claim: **(tried)** means that it ran, see [the results of the POCs](real-e2e-runs-results.poc.md). **(source)** means that a linked page says it. **(search)** means that it was only seen in a search result, so check it first. **(not tried)** means that nobody checked it here.

## Short answer

**The Mac at home of the owner is the main machine. A webhook of GitHub tells it when a pull request changes.**

| Place | Job | State |
| --- | --- | --- |
| **The Mac at home** | Skills, the board and MCP servers, on each change of a skill | Proposed. The receiver and its queue were tried in a cloud session, the Mac itself not yet. |
| **GitHub Actions** | Android and iOS, when a skill needs them | Tried, works |
| **Claude Code cloud session** | The same skill cases before a release, by hand, because only there GraphQL is blocked | Reading a ticket was tried and works. The board was tried and cannot be reached. |
| **A VPS with Linux** | Takes the place of the Mac if the Mac is off too often. The design is the same, only iOS is missing. | Not tried |

Decided by the project owner on 2026-12-29: the GitHub account is used only for this project, and the owner takes care of the protection of the Mac. So this document does not design it.

## The solution

```mermaid
flowchart LR
    G[GitHub<br/>pull request changes] -->|webhook| T[Tunnel<br/>fixed address]
    subgraph Mac[Mac at home]
        R[Receiver<br/>checks and saves] --> Q[(Queue<br/>one row for each<br/>pull request)]
        Q --> W[Worker<br/>one job at a time]
        W --> C[claude -p<br/>with sb of this commit]
    end
    T --> R
    C --> B[(Test repo and board)]
    W -->|result| G
```

The receiver and the worker are apart. The receiver only saves the event and answers in milliseconds. The worker takes minutes. So GitHub never waits for a test, and many events do no harm.

### 1. The webhook in GitHub

In the settings of the repo, under **Webhooks**:

| Setting | Value |
| --- | --- |
| Payload URL | The fixed address of the tunnel, such as `https://hooks.example.com/github` |
| Content type | `application/json` |
| Secret | A long random text. The Mac has the same one. |
| Events | Only **Pull requests** |

GitHub sends the number, the action and the newest commit of the pull request. The actions `opened`, `synchronize` (a new push), `reopened` and `ready_for_review` start a job. `closed` removes it. All others are ignored.

### 2. The way to the Mac

The Mac at home has no fixed address, and the router lets nobody in. A tunnel solves both: a small program on the Mac opens the connection to the outside and keeps it, and the provider gives it a fixed address. No port of the router is opened.

| Tunnel | Good | Not good |
| --- | --- | --- |
| **Cloudflare Tunnel** (proposed) | Fixed address under an own domain, starts [as a service on macOS](https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/as-a-service/macos/) (search) | The domain must be managed there |
| [Tailscale Funnel](https://tailscale.com/kb/1223/funnel) | Fixed address without an own domain (not checked) | One more account and app |
| A forwarding service such as [smee.io](https://smee.io/) | Fast to try, GitHub [names it for tests](https://docs.github.com/en/webhooks/using-webhooks/handling-webhook-deliveries) | Only for tests |

### 3. The receiver

A small Python program with only the standard library. macOS starts it by itself and starts it again after a crash (`launchd`). For each event it does this, in this order:

1. Compare the signature `X-Hub-Signature-256` with the secret. A wrong one gets HTTP 401.
2. Ignore what is not needed: other events, other repos, and a pull request from a fork.
3. Look at the number of the delivery, `X-GitHub-Delivery`. The same one is saved only once, because GitHub [uses the same number when it sends an event again](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks).
4. Save the event into the queue, a file of SQLite. An event that is older than the one in the queue is ignored, because events can arrive in another order. The same commit again, such as after `ready_for_review`, neither stops nor repeats its job.
5. Answer with HTTP 202. GitHub wants an answer [within 10 seconds](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks). In the trial it took less than half a second.

### 4. Many events in a short time

The queue does not hold events. It holds **one row for each pull request, with the newest commit**. A new push replaces the commit in the row. So 20 pushes to one pull request are one job, not 20.

```mermaid
stateDiagram-v2
    [*] --> Waiting: first event
    Waiting --> Waiting: new push, newest commit replaces the old one
    Waiting --> Running: 60 seconds quiet, or 10 minutes without a result
    Running --> Waiting: new push, stops the job if it did not start after 10 minutes
    Running --> Done: passed or failed
    Done --> Waiting: new push
    Waiting --> [*]: pull request closed
    Done --> [*]: pull request closed
    Running --> [*]: pull request closed
```

| Case | What happens | Trial |
| --- | --- | --- |
| Many pushes to one pull request | Wait until 60 seconds without a push, then test only the newest commit | 20 pushes, 1 job |
| Pushes without end, close together or some minutes apart | If the oldest untested push waits for a result for 10 minutes, the next job starts at once, and new pushes do not stop it. After its result, the 10 minutes begin again. The time behind the job of another pull request does not count. | Works |
| Many pull requests at once | One job after the other, the oldest first. They share one test board, so two at once would disturb each other. | 200 events for 10 pull requests, 10 jobs, never two at once |
| A push during the job of the same pull request | Stop the old job, test the new commit. Only a job that started after the 10 minutes goes on. | Works |
| The pull request is closed | Remove the job, or stop it | Works |
| The same event twice | Saved once | Works |
| The receiver, or the whole Mac, stops during a job | The queue is a file. What is left of the old job is ended, then it starts again. | Works on Linux if the receiver is killed. A crash or restart of the Mac was not tried. |
| A job hangs, or does not want to end | It is ended by force at its time limit, or if a newer commit came. A job that started after the 10 minutes ends only at its limit, or if the pull request is closed. Programs that it started are ended too, also in another process group. | Works |
| The worker itself fails | The whole program ends, and macOS starts it again | The end was tried, the start by macOS not |

The two times, 60 seconds and 10 minutes, are a proposal. Both are settings. The trial used shorter ones, see [the results](real-e2e-runs-results.poc.md#9-webhook-and-queue).

### 5. The job

1. Before the worker starts a job, it asks GitHub for the newest commit and the changed files of the pull request. If the queue has another commit, the worker writes the newest one into the row while the row still waits. Only then it starts the job. If the pull request is closed or comes from a fork, no job starts.
2. Choose the cases: those of the changed skills. A shared file, such as the manifest, needs all cases. If only text such as a README changed, report "no case needed".
3. Set the status of the commit to `pending`, with the text "running".
4. Load exactly this commit, and run each case with `claude -p` in a clone of the test repo. Before each case, a script checks that the repo and its board are the test ones. If not, or if it cannot read them, the job stops.
5. A script reads the real ticket and the board and decides. The answer of the agent alone never counts.
6. Set the status to `success` or `failure`, with time and cost in the text. Write the numbers of each case as a comment in the pull request, always the same comment.

**Time limit:** 10 minutes for each case of the job, and at least 30 minutes. How long a real case takes was not measured. The first cases on the Mac show it, then the owner sets the number. A pull request runs each case once. The 3 runs for each case are only for the benchmark. If the worker ends a job because of this limit, the worker itself sets the status to `failure`. If it cannot start the job, it sets `error`, because no case ran. If a newer commit or the closing of the pull request stops the job, the worker sets `error` with the reason. Else the commit would show "running" for good. If GitHub or Claude does not answer, the job is tried again at most 2 times. After that, the worker sets `error` with the reason. A failed case is not repeated: it is a result.

**How `claude -p` is called:** with `--setting-sources project`, so that the settings of the user on the Mac add no rights, with `--plugin-dir` and the `sb` of this commit, because this setting leaves out an installed `sb` ([tried](real-e2e-runs-results.poc.md#8-limits-of-the-agent)), with `--strict-mcp-config`, `--permission-mode dontAsk` and the allowed commands of the case. Commands that only read can run without being allowed ([tried](real-e2e-runs-results.poc.md#8-limits-of-the-agent)), so `ps`, `security` and reading files outside the working folder are denied by name with `--disallowedTools`. If this works on the Mac was not tried.

**Test tickets:** the Mac and the cloud session each have their own test repo, and in each one only one run goes at a time. So before each run, a script closes **all** open tickets of its test repo, whichever run left them there, also after a crash. Then a case never finds the ticket of another run as a duplicate.

### 6. Events that were missed

GitHub [does not send a failed event again](https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries). If the Mac is off, sleeps or has no internet, its events are lost. The same is true if saving fails.

So the worker catches up **once** after each start, each time the Mac wakes up, each time the tunnel is connected again, and after a failed save. It asks GitHub for the open pull requests and puts each one into the queue whose newest commit has no result on GitHub yet. A status `error` of a stopped job does not count as a result. This also resets a job that is finished in the queue, because its result did not reach GitHub. Pull requests from a fork are left out here too. It also removes the jobs of pull requests that are closed by now. This is one call after a break, not a call every few minutes.

**If the Mac stays off,** the pull request must not look finished. So the owner makes the status of the job a [required one](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) for the merge (not tried). Then a missing status blocks the merge, without any program outside the Mac. If no case is needed, the worker sets `success`. A pull request from a fork never gets the status, so there the owner decides.

## Why not the runner of GitHub

A runner of GitHub on the Mac could do the same without an own receiver, a tunnel and a queue: jobs wait up to [24 hours](https://docs.github.com/en/actions/reference/limits). It can also bring pushes together: with [`concurrency`](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency) for each pull request and a first step that waits 60 seconds (not tried). The reason against it is another one: this repo is public, and GitHub [advises against](https://docs.github.com/en/actions/reference/security/secure-use) an own runner for such a repo. If the webhook causes too much care, the runner in a private repo is the second way.

## Why the cloud session stays

In a cloud session, GitHub blocks GraphQL and the board (tried). On the Mac it does not. So a run on the Mac alone would not find an error like #120. The same cases run in a cloud session before a release, started by hand.

- **The same version:** at the start of each run, a script loads the cases and `sb` of the named commit. It does not use the setup script of the environment for this, because its files can be older. It writes the commit into the result, and stops if the installed `sb` is another one.
- **An own test repo,** so that it does not disturb a job on the Mac.
- **No real board:** the script tries to read the board first. It goes on only if GitHub answers with the known block of GraphQL, or if the board is the test board. Any other answer, such as a limit or an error of the server, stops the run.

## Each need

| Need | Possible | Where and how |
| --- | --- | --- |
| **Skills and agents for real** | Yes | `claude -p` with the `sb` of the commit, see [the job](#5-the-job). A skill read a real ticket in a cloud session (tried). `claude -p` runs in GitHub Actions in `code-review.yml` (tried), but a skill of `sb` did not run there yet (not tried). A skill that writes needs a test repo (not tried). |
| **Android emulator** | Yes, not in the cloud session | A Linux machine of GitHub with KVM: Android started, and a script tapped through the settings ([tried](real-e2e-runs-results.poc.md#6-android)). Without KVM it is not usable (tried). A cloud session has no KVM (tried). |
| **iOS simulator** | Yes, only on macOS | `macos-26` of GitHub: an iPhone simulator started, an app was built, a button tapped and the text checked ([tried](real-e2e-runs-results.poc.md#7-ios)). |
| **Google Stitch** | Yes, with an API key (not tried with a key) | The server answers and lists its tools without a key. A call needs one (tried). The key goes into the header `X-Goog-Api-Key`, see the [documentation](https://stitch.withgoogle.com/docs/mcp/setup) (search, the page could not be opened from here). |
| **Figma** | Yes, but not in GitHub Actions | As a connector in a cloud session: the session itself called it (tried), `claude -p` inside the session did not get the connector (tried). The official server [wants a sign-in in a browser](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation) and takes no personal token (search). On the Mac: sign in once (not tried). | <!-- privacy-copyright: ignore[HOST-5] public documentation of Figma, no file of a team -->
| **Other MCP servers** | Yes | A local server was installed and called by `claude -p` in a cloud session (tried). |
| **Install any tool** | Yes | Cloud session: root, `apt` and `npm` work, but only from allowed hosts (tried). GitHub: the Android SDK was installed, with `sudo` (tried). |

## What does not run in the cloud session

| Part | Reason | Where instead |
| --- | --- | --- |
| Android | No `/dev/kvm`. The host of the Android SDK is also not allowed in this environment. | GitHub Actions (tried). Second choice: the Mac |
| iOS | The session is Linux. Apple gives the simulator only with Xcode, on a Mac. | GitHub Actions (tried). Second choice: the Mac |
| The board | The proxy blocks GraphQL and the paths of a user | The Mac. Second choice: a VPS |
| Figma from the command line | It needs a sign-in in a browser | The Mac, with a Figma account that has only a test file. A VPS could do it too. |

## All solutions compared

| | GitHub Actions | Cloud session | Mac of the owner | VPS with Linux | Rented Mac |
| --- | --- | --- | --- | --- | --- |
| Skills for real | Yes (not tried with `sb`) | Yes, as a real cloud user has it. Reading a ticket (tried), writing (not tried) | Yes (not tried) | Yes (not tried) | Yes (not tried) |
| Android | Yes | No | Yes (not tried) | Only with KVM, which not every offer has (search, not tried) | Not tried |
| iOS | Yes | No | Yes (not tried) | No | Yes (not tried) |
| Stitch and Figma | Stitch with a key (not tried) | Stitch with a key (not tried), Figma as a connector of the session (tried), not with `claude -p` (tried) | Both (not tried) | Both, after a sign-in (not tried) | Both, after a sign-in (not tried) |
| Any tool | Yes | From allowed hosts | Yes | Yes | Yes |
| Starts | By hand, on a schedule or on an event | By hand, on a schedule, by an [API call](https://code.claude.com/docs/en/routines) or by another session | By hand or on an event through the webhook, computer must be on | The same | The same |
| Secrets | Environment with approval | A [network secret](https://code.claude.com/docs/en/cloud-environments) is saved outside the session and added by the proxy. The agent can read a normal variable. | Stay on the computer | On the machine: the owner protects it | The same |
| Machine cost | [Free for a public repo](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) | No price for a machine was found. It counts toward the plan. | None | Monthly, price not checked | Price not checked |
| Effort | Small | Small | Small to medium | High: updates, security, cleaning | High |
| Fresh machine for each run | Yes | Yes | No | Only if the owner builds it | Only if the owner builds it |
| Limits | 6 hours for a job, 5 macOS jobs at once ([source](https://docs.github.com/en/actions/reference/limits)) | 4 CPUs, 16 GB, 30 GB ([source](https://code.claude.com/docs/en/cloud-environments)) | One computer | What is paid for | What is paid for |

In every place, the model counts toward the Claude plan of the owner.

## Secrets

- **On the Mac only:** the secret of the webhook, a classic token of GitHub (`project`, `repo`), because a fine-grained one [cannot reach the board of a personal account](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens), and the key of Stitch. None of them is in this repo.
- **The Claude token** is on the Mac too. It is also a secret of this repo on GitHub, for the code review. An agent that drives Android or iOS in GitHub Actions would need it there as well.
- **A pull request from a fork starts nothing.** The receiver ignores it.
- **The agent gets only the commands of its case,** see [the job](#5-the-job).
- **Known risk, not solved here:** the scripts and hooks of a pull request run as the user of the Mac. The limits of the agent do not hold them. They could read these tokens, or leave something behind for a later run. Where the tokens are saved, which user runs the jobs, what is cleaned after a run and if a commit is approved first belongs to the protection of the Mac. The owner takes care of it, before the real tokens are saved there.
- **Comments in this repo are public.** So they hold only pass or fail and numbers. The answers of the agent stay on the Mac.

## Performance and effort of a run

| What | From where |
| --- | --- |
| Time, turns, tokens, cost of the model | `claude -p --output-format json`: `duration_ms`, `num_turns`, `usage`, `total_cost_usd` (tried). The cost is [an estimate](https://code.claude.com/docs/en/headless). |
| Time of the machine | Start and end of each job and step, from the API of GitHub Actions (tried) |
| Time to start a device | A timer in the script (tried) |
| Quality | Passed cases of all cases, 3 runs for each case, because a model does not always do the same |
| Effort of people | Minutes of the owner for each run. Written by hand. |

One table for each version of a skill, in its `benchmark.md`. Compare it only with runs in the same place.

## What the project owner controls

| Controlled by the owner | Not controlled by the owner |
| --- | --- |
| The Mac, the receiver, the queue and all tokens | When GitHub sends an event, and what it holds |
| Which changes start a job, how long to wait, how many jobs run | The service of the tunnel |
| The test repo and the test board | The block of GraphQL in a cloud session |
| The versions of `sb`, Claude Code, Android and Xcode on the Mac | The answers of the model, and failures of Claude |

## Steps to build it

Each step can be one ticket.

1. **Receiver and queue:** the code of the trial, with tests, as a service of macOS.
2. **Tunnel and webhook:** the owner sets the address, the secret and the event **Pull requests**.
3. **The worker with one real case:** `estimate-story-point` first, then `create-ticket` with the test board. The owner creates the test repo and the test board and links them. The second test repo, for the cloud session, comes with step 6.
4. **Catch up** after a start, a wake-up, a new connection of the tunnel and a failed save.
5. **Result in the pull request:** status and comment. Then the owner makes the status required.
6. **The cases of all skills**, also in a cloud session before a release.
7. **MCP cases:** Stitch with a key, Figma with a sign-in on the Mac.
8. **Android and iOS** in GitHub Actions, when a skill needs them. The commands are in [the results](real-e2e-runs-results.poc.md#6-android).

After step 3, the Mac knows if a skill does something wrong in the real repo or on the real board. After step 5, the pull request shows it. The error of #120, that a cloud session blocks GraphQL, shows only after step 6, because it does not happen on the Mac.

## What must be proven on the Mac

Steps 1 to 4 are proven if all of this works:

| Check | Passed if |
| --- | --- |
| A push to a pull request | The event is in the queue within 5 seconds |
| 10 pushes within one minute | One job, with the newest commit |
| The Mac sleeps during a push | The job starts after it wakes up |
| The Mac sleeps for 40 minutes during a job | The job goes on after it wakes up, the time asleep does not count |
| The internet is off during a push | The job starts after the connection is back |
| The receiver is killed during a job | The old job is ended, then the job runs again |
| The Mac is restarted | Receiver, tunnel and worker are there again without help |
| `create-ticket` for real | The ticket is on the test board, read by a script |

If the Mac is off too often, the same programs move to a VPS with Linux.

## Open points

- The tunnel and a real event of GitHub were not tried. They need the domain and the settings of the owner.
- The worker looks once in a second for programs that leave the process group of a job. One that leaves faster and loses its parent, or that is left after a crash of the receiver, can go on.
- An agent that drives a phone was not tried. The taps of the POCs came from scripts.
- What is written about the Mac and a VPS without a link is an assumption until it is tried.

## Conclusion

**Choose the Mac at home with a webhook, a tunnel and an own queue.** The receiver saves each event at once, the queue keeps only the newest commit of each pull request, and the worker runs one job at a time. This part was tried with 200 events. Start with steps 1 to 3.
