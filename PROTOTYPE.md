# Baseline • NBA Forecast for Labs

The deployable website is **public/index.html**. It runs inside the browser without remote scripts, API keys, GPU, database or Mac. Only serve this one file. The Python model and source data stay outside the web root.

## Publish on the Linux host

Extract the archive outside your web root. From this directory, run the following on Labs, substituting the document root of the intended virtual host.

```sh
sh install.sh /absolute/path/to/site-document-root
```

This creates /nba/ under that site and atomically publishes index.html without changing DNS, firewall, ports or web-server configuration. The site inherits the chosen virtual host's access controls. Use a host with matching visibility. Check the hostname, site root and static-file rules before publishing. The server must allow the page's inline script and styles. An existing unrelated nba directory will not be replaced. For container hosting use the actual mounted site directory. For a Git-managed site add public/index.html as nba/index.html in its normal source tree and use its release workflow.

Check the resulting /nba/ URL in the browser. Verify that the December 16 forecast appears and the team selector works. To take it down, move only the managed nba directory outside the document root after verifying its contents.

## Model and refresh

The included snapshot uses games through December 16, 2026. Market is a separate December 15 morning board matched to December 14 results. Scenario controls run 10,000 simulations locally with a fixed seed. The baseline runs 50,000 simulations. The simulation adjusts one team's expected margin over all remaining games using the fitted slopes. Slight changes under a zero adjustment are Monte Carlo variation.

To regenerate on Linux with Python 3.12, from this directory run the following.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r engine/requirements.txt
.venv/bin/python engine/run.py --test
.venv/bin/python build.py
```

Run install.sh again to publish the new build. For newer source data, see engine/README.md and run engine/prepare.py with matching complete CSV files before engine/run.py. The historical market snapshot stays pinned. Refresh is manual. Do not serve engine/results/NBA-Forecast.html by mistake. It is the previous interface retained for reproducibility. The updated site is built using ui.html and build.py.
