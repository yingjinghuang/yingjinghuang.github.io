# Yingjing Huang | Static academic homepage

## Preview

Open `dist/index.html` in a browser. All site pages, research illustrations, profile photo, fonts, and the two-page CV are local. Hosted articles, research resources, and course sites are external links. The self-contained HTML review copy is generated separately. Its hash navigation is only for sharing the review, while the actual site uses individual HTML pages.

## Content

- Add awarded research funding to `content/grants.json`. Include the project title, role, amount, dates, funding body, and links to the university record and funding program. Grants has its own main navigation link.
- Experience and the online CV share institution marks in `content/experiences.json`. Service roles use the image field in `content/services.json`. Both read local files from `dist/assets/img/marks/`. Awards use the travel, fellowship, scholarship and distinction icons defined in `generate.py`.
- Name shared PDFs `YYYY-Venue-Type-ShortTitle.pdf`. Use the publication year for a Paper and the event year for Slides or a Poster. For example, `2023-CEUS-Paper-VisionLSTM.pdf` and `2024-AAG-Slides-VisionLSTM.pdf` describe the same work. Rename the existing Drive file in place to preserve its link.
- In `content/talks.json`, set `paper` to the published BibTeX key. The entry uses the paper title unless a separate talk title is supplied. Add the public `slides` or `poster` URL once here. Both Talks and Publications will link to that file. Keep the article PDF in `content/papers.bib` and use `linkitems` for other resources such as videos.
The public site in `dist/` works on a static file host. It has no server, runtime package manager, Ruby, or Jekyll requirement. Update the source once and refresh the HTML locally with Python 3.10 or later. No changes are pushed by any of these scripts.

- Edit `content/profile.json` for the bio, employer and contact details. The introduction array contains one paragraph per line and supports **bold** and Markdown links. The description field is the short search snippet. Home shows email, Google Scholar, GitHub, ORCID and LinkedIn. The CV page also links to ResearchGate. A single copyright line closes each page. ProfileHan.woff is a Noto Sans CJK SC subset for the names in this bio. Other Chinese characters use the available system fonts.
- The journal gallery and list share the entries in `content/services.json`. Set the journal name, landing page, cover filename and credit URL. Thumbnails are stored in `dist/assets/img/journals/` and load locally in both versions.
- The favicon and header use the same vector compass in `dist/assets/img/compass.svg`.
- The author filter uses the first name in each paper’s author list. For a documented shared first authorship, set `co_first = {true},` in that entry. For corresponding or co-corresponding authorship, set `corresponding = {true},`. Both filters can match the same paper. Other co-author covers the remaining entries. The exported BibTeX omits these flags.
- Keep `content/papers.bib` restricted to published papers, including online-first articles and conference papers released by their organizers. If only a conference or workshop edition is public, supply its version label and put the organizer’s public manuscript link in `url` for the title and BibTeX. Use `pdf` for the public copy in Drive. Verify the paper title and access before linking. The DOI button is hidden for these versions. Once the proceedings record resolves, verify the metadata and remove the version field. The alias field supports original-language searches. Verify publisher status before adding an entry. Use one field per line following the existing entries. The small reader handles this format and is not a general BibTeX parser.
- Edit the ordered list in `content/highlights.json` to change Research Highlights below News. Each entry has a short title (highlight), summary (finding) and SVG filename (artwork). Reference an existing paper by its BibTeX key to link to the citation and reuse its full title, venue and year. The optional short_venue field shortens conference names. Set link_to_site to true to use the official companion website for the highlight. The template places the full paper title under the short heading and formats the venue and year together. Only include publicly released work. The publication list uses links to resources and BibTeX controls. Illustrations belong in Research Highlights. The summaries and optional website, code, dataset and pdf links are omitted from exported BibTeX.
- The four most recent items in `content/news.json` appear on the home page. The optional emoji field is shared between the home summary and news archive. Keep inline emoji in the text and summary. Short summaries can be supplied separately from full texts. The text and summary fields permit trusted HTML. Preserve existing item IDs. News with a title has a separate detail page.
- Other pages read the corresponding JSON files. Course links point to the existing course sites.
- The common layout is in `generate.py`. Presentation and interaction live in `dist/assets/style.css` and `dist/assets/site.js`. The topographic pattern and research drawings are decorative illustrations. They do not represent measured geographic data.
- The PDF is already included. To revise the public CV, edit `cv.py`, use a local environment with ReportLab and fontTools installed, then run `python cv.py`. Check the PDF visually before any release. The CV is a short selection of published work.

## Refresh and verify

The build reads local PNG, JPEG, WebP and SVG dimensions to reserve space for logos, covers and news images. Use an SVG with a viewBox. Size the surrounding layout in CSS and leave the artwork proportional. The HTML includes bounded fallback dimensions for slow or outdated stylesheets. Changes to CSS or JavaScript automatically refresh the version in the page links.

Run these commands from this folder. If a news or other page is retired, remove that retired page from the local output after checking its path. Verification catches extra pages.

```sh
python generate.py
python verify.py
python preview.py
```

The last command makes `Yingjing_Huang_Preview.html` with embedded files and no analytics. Keep it outside the served directory. It can be opened locally in a browser. Only copy trusted material into the source data. Review all new entries manually for release status.

## GitHub Pages

Pushes to main run .github/workflows/deploy.yml. The workflow refreshes and verifies the static pages with the standard Python library and publishes only dist/ on https://yingjinghuang.github.io/. Generated pages and assets are checked in for offline use. The single-file preview is excluded. No Ruby, Jekyll or client framework is required. The inherited Cloudflare analytics runs only on the production HTTPS hostname.

Existing section URLs, the CV and the old news URLs are preserved. The original Jekyll site is available in [the previous revision](https://github.com/yingjinghuang/yingjinghuang.github.io/tree/db7a93a91bf96b28a08703aee1697a13fc780324). If a rollback is needed, revert the migration commit in Git and review subsequent content changes.

## Sources and licenses

The Vienna grant links to the [University of Vienna project record](https://ucrisportal.univie.ac.at/en/projects/kartierung-der-urbanen-lebendigkeit-in-wien-ein-geoai-framework-z/) and the [City of Vienna funding program](https://www.wien.gv.at/amtswege/hochschuljubilaeumsfonds). The city mark comes from the program page. Institution and conference marks identify their respective organizations. Sources include the [University of Vienna seal](https://commons.wikimedia.org/wiki/File:Seal_of_the_University_of_Vienna.svg) (vector by Lệ Xuân), [MIT wordmark](https://commons.wikimedia.org/wiki/File:MIT_2023_red_logo.svg), [Peking University](https://vim.pku.edu.cn/xzzq/), [Wuhan University](https://www.whu.edu.cn/xxgk/wdbs.htm), [AGILE](https://agile-gi.eu/templates/agile_gi_eu/images/favicon.png) and the [TUS cover from Sage](https://services.sagepub.com/wp-content/uploads/2026/04/TUS.jpg).

Profile, publication metadata, teaching, news and photographs come from the public personal site. The four highlights use [spatiotemporal contrastive learning](https://doi.org/10.1016/j.compenvurbsys.2025.102393), the [reproducibility study and demo](https://yingjinghuang.github.io/Reproducibility4UrbanPerception/) with its [archived data](https://doi.org/10.5281/zenodo.22118584), [No True Greenery](https://doi.org/10.1016/j.buildenv.2024.112395) and [Vision-LSTM](https://doi.org/10.1016/j.compenvurbsys.2023.102043). The conference versions are available from the [SIGSPATIAL program](https://sigspatial2026.sigspatial.org/detailed-program.html) and the [FM4Urban program](https://fm4urban.github.io/). The font license files for DM Sans, Fraunces and the subset of Noto Sans CJK SC are in `dist/assets/fonts/`. Retain them with the font files.


The full introduction and its linked names come from the [original biography](https://github.com/yingjinghuang/yingjinghuang.github.io/blob/db7a93a91bf96b28a08703aee1697a13fc780324/_pages/about.md). Cover images identify journals only. The pictured issues do not imply that the reviewer worked on their contents. Cover art belongs to the respective rights holders. See the coverSource field of each journal in the service data for individual credits. The gallery uses thumbnails from Elsevier, Taylor & Francis, Springer Nature, Wuhan University, the journal portal for Journal of Transportation Engineering and Information, NUS Urban Analytics Lab and LetPub.
