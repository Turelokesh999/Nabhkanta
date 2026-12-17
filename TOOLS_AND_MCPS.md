# Tools

P1, P2 and P3 need only a browser, a text editor and Git. The rest is for P4.

## On P4's laptop (checked 18 Dec 2026)

| Tool | Version | Used for |
|---|---|---|
| Python | 3.13.14 | The pipeline |
| requests | 2.34.2 | Downloads |
| numpy, scipy | 2.5.1, 1.18.1 | Maths |
| rasterio, pyproj | 1.5.2, 3.8.0 | Satellite images and map positions |
| lightgbm, scikit-learn | 4.7.0, 1.9.0 | The waste-surface model and its score |
| pillow | 12.3.0 | Website images |
| shapely, openpyxl | 2.2.0, 3.1.5 | One-off setup work, not needed by the pipeline |
| Git, GitHub CLI | 2.55.0, 2.101.0 | Branches and pull requests |

`sliderule` 5.9.1 is installed but not used: its service needs a login.

## MCP servers used by P4's Claude Code

| Server | Used for |
|---|---|
| Playwright | Opening our pages, screenshots, reading the dashboard |
| Exa | Finding and reading sources |
| Paper Search | Checking papers in Crossref |
| Context7 | Current documentation for libraries |

They help P4 work. The project runs without them, and no key is stored in this repo.
