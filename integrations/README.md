# DevNexusAI Integration Layer

Vendor-neutral probe interfaces live in `src/devnexus/integrations.py`:
- **MCP**: `MCPIntegration` (project configs + IDE-managed status)
- **Git & Git Hosting**: `GitIntegration`, `GitHostIntegration` (`gh` / `glab`)
- **Testing**: `TestingIntegration` (`pytest`, `playwright`, `hercules`)
- **Filesystem**: `FilesystemIntegration` (workspace boundary)
- **CI/CD**: `CICDIntegration` (`.gitlab-ci.yml`)
- **Infrastructure**: `DockerIntegration` (`docker` binary probe)

Run live probes: `python scripts/ide_sync.py integrations`
See verified status: `knowledge/integrations/tooling-status.md`.
