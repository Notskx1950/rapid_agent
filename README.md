# InvariantGuard MVP

InvariantGuard is a minimal physics-aware CI agent for scientific computing repositories.
It reads a merge-request-like input, classifies the scientific system being changed,
runs deterministic invariant checks, and emits a review report that can be posted to
GitLab later.

This MVP intentionally keeps the core deterministic:

- heat equation: mass conservation under no-flux boundaries
- orbital mechanics: total specific energy drift
- wave equation: CFL stability threshold

The current implementation uses a local JSON merge request fixture so the hackathon
demo can run without live GitLab credentials. The interfaces are split so a GitLab MCP
client, Gemini planner, dashboard, and patch generator can be added without rewriting
the invariant library.

## Quick Start

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .\invariantguard-mvp
.\.venv\Scripts\invariantguard.exe review .\invariantguard-mvp\examples\heat_boundary_bug_mr.json
.\.venv\Scripts\python.exe -m unittest discover .\invariantguard-mvp\tests
```

## Demo Commands

Run the main heat-equation MR demo:

```powershell
.\.venv\Scripts\invariantguard.exe review .\invariantguard-mvp\examples\heat_boundary_bug_mr.json
```

Run the same domain after a fixed boundary update:

```powershell
.\.venv\Scripts\invariantguard.exe review .\invariantguard-mvp\examples\heat_boundary_fixed_mr.json
```

Run the additional MVP scenarios:

```powershell
.\.venv\Scripts\invariantguard.exe review .\invariantguard-mvp\examples\orbit_unit_bug_mr.json
.\.venv\Scripts\invariantguard.exe review .\invariantguard-mvp\examples\wave_cfl_bug_mr.json
```

## Project Shape

```text
src/invariantguard/
  agent/            heuristic planner for MVP classification
  checkers/         deterministic invariant checkers
  integrations/     local fixture loader and GitLab client boundary
  simulations/      small scientific toy systems for evidence generation
  cli.py            local demo entrypoint
  runner.py         plan execution and diagnosis
  report.py         MR-comment-style report rendering
```

## Next R&D Steps

- Replace local JSON fixtures with GitLab MCP merge request reads.
- Add a Gemini planner that returns a structured `CheckPlan`.
- Convert generated reports into GitLab MR comments.
- Generate test files or patch suggestions after failed checks.
- Add a Streamlit or web dashboard for before/after plots.
