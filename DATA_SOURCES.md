# Source register

See pilot/sources/registry.py for the machine-readable catalog and [STAGING.md](docs/STAGING.md) for tests. Only GDELT and Board feeds are active. Additional parsers are offline contracts. Verify provider schemas, quotas, rights and authentication before enabling any network adapter.

## Phase 1 pilot activation

GDELT exports and Federal Reserve RSS only. Each poll fetches one current window with a cap of 40 distinct records per adapter. Select CAMEO roots 04, 06 and 13–19 with locations. Filter order and feed order bias coverage. GDELT labels are derived from codes and actors, not publisher headlines. Source date, index time and receipt are separate, and upstream clocks may differ. Never use this sample for incident rates. No article bodies stored.


Checks from the cloud workspace on 2026-12-23 UTC. One-time unauthenticated reads establish reachability only. No credentials, subscriptions, ingestion or persistent feed configuration. Feed item counts describe responses, never independent events.

## GDELT Cloud versus GDELT Project

Reviewed the [organisation](https://github.com/gdelt-cloud), [demos](https://github.com/gdelt-cloud/demos), [plugins](https://github.com/gdelt-cloud/plugins) and [EventBench](https://github.com/gdelt-cloud/eventbench). The demos assemble structured events, story clusters, entities and optional infrastructure exposure through REST into static reports. Plugins expose REST and MCP retrieval. The published model links CAMEO+/ACLED-aligned event codes to reporting and resolved entities across news, filings, sanctions and assets. Taxonomy alignment does not grant ACLED data rights. The public repositories do not establish the proprietary extraction algorithm or its accuracy.

Borrow separation of events, coverage and actors, evidence drill-down and benchmark-driven evaluation. Keep independent IDs, extraction versions and human-reviewed merges. Demos and plugins describe MIT terms and EventBench lists MIT. Check individual files and [dataset rights](https://docs.gdeltcloud.com/data/catalog) separately, especially article text and energy assets. No code copied. [Cloud pricing](https://gdeltcloud.com/pricing) showed MCP-only free access without REST or bulk files and Personal at $59/month. No authenticated calls tested. Exclude Cloud REST from the free design.

| Endpoint | Observed | Decision |
|---|---|---|
| [GDELT 2 manifest](https://data.gdeltproject.org/gdeltv2/lastupdate.txt) | HTTP 200. HTTPS export for 20261223054500 passed ZIP integrity and contained 1,061 tab-separated rows with 61 fields each | Pilot coded reports only. [Terms](https://www.gdeltproject.org/about.html) permit dataset redistribution with GDELT Project citation and link. Publisher articles have separate rights |
| [DOC query](https://api.gdeltproject.org/api/v2/doc/doc?query=india&mode=artlist&format=json&maxrecords=5) | HTTP 503 upstream timeout | Keep inherited adapter disabled. Retest before relying on it |
| [Federal Reserve releases](https://www.federalreserve.gov/feeds/press_all.xml) | HTTP 200, 20 RSS items | Pilot official claims, dates, titles and links. [Board terms](https://www.federalreserve.gov/disclaimer.htm) generally allow government material with exceptions. Exclude third-party assets and restricted material |
| [World Bank GDP](https://api.worldbank.org/v2/country/IND/indicator/NY.GDP.MKTP.CD?format=json&per_page=1) | HTTP 200, JSON metadata and 2025 India observation record | Later historical context. Verify series-specific rights and attribution against [terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) before display |
| [BBC](https://feeds.bbci.co.uk/news/world/rss.xml), [Al Jazeera](https://www.aljazeera.com/xml/rss/all.xml), [France 24](https://www.france24.com/en/rss), [DW](https://rss.dw.com/rdf/rss-en-all) | XML parsed with 35, 25, 24 and 132 items respectively | Existing adapters only. Hold public reuse until each publisher’s terms and polling rules are recorded |

No numeric request ceiling established for pilot endpoints. Before activation review provider guidance again. Proposed internal limits are one manifest and latest export per six-hour run and one conditional RSS request, no concurrency per host, stop on 429 and honour Retry-After. This deliberately samples windows. Display window times and gaps. A manifest alone cannot recover missed intervals. Never extrapolate a global incident rate. Filter before persistence and measure actual bytes per retained record.

Defer ACLED, SIPRI, IMF, Comtrade, FRED, WTO, FIRMS, other satellite, maritime, aviation, sanctions, procurement, defence, embassy, election, technology, research and commodity feeds. No availability or rights claims for those sources. For each require owner, API sample, key requirements, commercial and redistribution scope, retention, attribution, rate and cost ceilings, freshness, correction policy and a disabled-by-default adapter test.
