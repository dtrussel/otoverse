# Agent skills

This repository vendors a subset of [Matt Pocock's agent skills](https://github.com/mattpocock/skills)
for AI-assisted development. They live in `.claude/skills/` (one folder per skill, copied, not
symlinked) and are pinned by commit in `skills-lock.json`. Both are under version control.

## Installed skills

All skills from the upstream `engineering` group and the productivity skills that apply to a
solo, issue-driven project:

| When you want to…                                    | Skill                                                   |
| ---------------------------------------------------- | ------------------------------------------------------- |
| Find the right skill or flow                         | `ask-matt`                                              |
| Stress-test a plan or design                         | `grill-me`, `grilling`, `grill-with-docs` (writes ADRs) |
| Turn a discussion into a spec / tickets              | `to-spec`, `to-tickets`, `to-questionnaire`             |
| Plan a large multi-session effort                    | `wayfinder`                                             |
| Implement a ticket or spec                           | `implement`, `implement-spec`                           |
| Build test-first                                     | `tdd`                                                   |
| Debug a failure or regression                        | `diagnosing-bugs`                                       |
| Design or deepen a module                            | `codebase-design`, `improve-codebase-architecture`      |
| Record glossary terms and decisions                  | `domain-modeling`                                       |
| Research a question against primary sources          | `research`                                              |
| Throwaway prototype to answer a design question      | `prototype`                                             |
| Review a branch against standards and spec           | `code-review`                                           |
| Write a PR description                               | `pr`                                                    |
| Triage issues                                        | `triage`                                                |
| Walk a human through manual steps (e.g. Pages setup) | `wizard`                                                |
| Hand work to another agent / reflect on a session    | `handoff`, `retro`                                      |
| Learn a concept / re-pitch an explanation            | `teach`, `wait-what`                                    |
| Edit AGENTS.md or skills                             | `writing-for-agents`                                    |
| Re-run the repo configuration                        | `setup-matt-pocock-skills`                              |

Not installed (not applicable here): writing/course-authoring skills, `ea`, `software-factory`,
`perfect-docs`, `setup-ts-deep-modules`, `git-guardrails-claude-code`, `migrate-to-shoehorn`,
`scaffold-exercises`, `claude-handoff`, `loop-me`.

> Name clash: Claude Code also ships a built-in `/code-review`. The project skill in
> `.claude/skills/code-review` takes precedence inside this repository.

## Configuration

`/setup-matt-pocock-skills` was run with its recommended defaults:

- **Issue tracker:** GitHub Issues on `dtrussel/otoverse` → [`issue-tracker.md`](./issue-tracker.md)
- **Triage labels:** default vocabulary → [`triage-labels.md`](./triage-labels.md). Created on GitHub, with the backlog, by `python3 tools/github/seed_issues.py`
- **Domain docs:** single context: `GLOSSARY.md` + `docs/adr/` → [`domain.md`](./domain.md)

## Installation (fresh clone)

Nothing to do: the skills are committed. To restore them exactly from the lockfile instead:

```sh
npx skills@latest install --frozen-lockfile
```

Never install them globally (`-g`) for this project; that would duplicate them.

## Verifying discovery

```sh
npx skills@latest list          # should list every skill under ./.claude/skills
```

In Claude Code, the skills appear in the `/` menu (e.g. `/tdd`). Agents that read `AGENTS.md`
but not `.claude/skills` can open `.claude/skills/<name>/SKILL.md` directly.

## Updating

```sh
npx skills@latest update -p -y        # pull newer upstream versions, rewrites skills-lock.json
git diff .claude/skills skills-lock.json   # review: skills run with full agent permissions
```

To add one more upstream skill:

```sh
npx skills@latest add mattpocock/skills -p -y -a claude-code --skill <name>
```

Commit `.claude/skills/` and `skills-lock.json` together.
