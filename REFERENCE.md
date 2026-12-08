# Website Reference (landonmotz.com)

Personal site: work, writing and notes. Built Dec 8, 2026. Same pattern as libertyfreedomgun.com, minus the AI robot. Nothing runs on the NAS or the desktop.

Keep real secret values out of this file. This site has no secrets.

---

## 1. The map

| Job | Where | Cost |
|---|---|---|
| **Domain and DNS** | Porkbun | Yearly domain renewal |
| **Code and posts** | GitHub repo `landonmotz/landonmotz.com` (public) | Free |
| **Hosting** | GitHub Pages, deployed by GitHub Actions | Free |
| **Writing screen** | Pages CMS (app.pagescms.org) | Free |

**The one idea:** every post is a text file in `content/`. Any change to the repo rebuilds the site, and it goes live about a minute later. Pages CMS is a friendly editor that saves those files for you.

---

## 2. How a post gets published

1. Open app.pagescms.org and pick the repo.
2. **Writing > Add an entry.** Fill in the title and write the post.
3. **Save.** Pages CMS commits the file to `content/posts/`.
4. The commit starts `deploy.yml`, which runs `build.py`.
5. GitHub Pages publishes the result.

No Pages CMS? Add or edit the `.md` file on GitHub directly. Same result.

---

## 3. Addresses

| Thing | Value |
|---|---|
| Site | `https://landonmotz.com` |
| Post link pattern | `https://landonmotz.com/writing/<slug>/` |
| Work link pattern | `https://landonmotz.com/work/<slug>/` |
| RSS feed | `https://landonmotz.com/feed.xml` |
| Repo | `https://github.com/landonmotz/landonmotz.com` |
| Editor | `https://app.pagescms.org` |

The slug is the filename without the date and `.md`. `2026-12-08-hello-world.md` becomes `hello-world`.

---

## 4. DNS (Porkbun)

Same records as libertyfreedomgun.com.

| Type | Host | Answer |
|---|---|---|
| A | *(blank)* | `185.199.108.153` |
| A | *(blank)* | `185.199.109.153` |
| A | *(blank)* | `185.199.110.153` |
| A | *(blank)* | `185.199.111.153` |
| CNAME | `www` | `landonmotz.github.io` |

Remove Porkbun's parking `ALIAS` and wildcard `*` `CNAME` records. Keep any `MX` and SPF `TXT` records.

---

## 5. GitHub settings that matter

| Setting | Where | Value |
|---|---|---|
| Pages source | Settings > Pages > Build and deployment | **GitHub Actions** |
| Custom domain | Settings > Pages > Custom domain | `landonmotz.com` |
| Enforce HTTPS | Settings > Pages | On |
| Pages CMS access | github.com/settings/installations | Pages CMS app, this repo only |

Ignore the "GitHub Pages Jekyll" and "Static HTML" suggestion boxes on the Pages screen.

---

## 6. Repo layout

| Path | What it is |
|---|---|
| `content/posts/` | One `.md` file per blog post |
| `content/work/` | One `.md` file per project |
| `content/pages/about.md` | The About page |
| `content/site.yml` | Name, home intro, email, footer links |
| `images/` | Uploaded photos. Pages CMS saves here. |
| `static/` | `style.css`, `favicon.svg`, `apple-touch-icon.png`, `share.png` |
| `build.py` | Turns content into the website. Settings at the top. |
| `.pages.yml` | Decides what Pages CMS shows and which fields each entry has |
| `.github/workflows/deploy.yml` | Builds and publishes the site |
| `README.md` | Short how-to on the repo's front page |

`public/` is the built site. It only exists inside the deploy run.

---

## 7. Post file format

```
---
title: Hello, world
date: 2026-12-08
summary: One line. Shows in link previews.
tags:
  - meta
draft: false
---
The post, in Markdown.

## A subheading

![Photo caption](/images/photo.jpg)
```

Work files add `role`, `tools`, `link`, `image` and `image_alt`.

| Rule | Detail |
|---|---|
| Required | Only `title` |
| Hiding | `draft: true`, or a filename starting with `_` |
| Privacy | Drafts are hidden from the site but **readable in the public repo**. Keep private writing elsewhere. |
| Deleting | Delete the file (trash icon in Pages CMS) |
| Order | Newest date first |

---

## 8. Settings you can change

| Where | Setting | Current value |
|---|---|---|
| Pages CMS > Site settings | Name, tagline, intro, email, links | Edit in the form |
| `build.py` | `HIDE_FROM_SEARCH_ENGINES` | `False` (Google can find the site) |
| `build.py` | `RECENT_POSTS_ON_HOME` | 5 |
| `static/style.css` | Colors and fonts | Top of the file, in `:root` |

**Design:** fog `#E7EBE6`, pine ink `#18201D`, graphite `#56615C`, cobalt links `#2448C9`. Dark mode follows the visitor's device. Fonts from Google Fonts: Bricolage Grotesque (headings and interface), Literata (post text).

---

## 9. Troubleshooting

**Change doesn't show.** Pages caches for about 10 minutes. Hard refresh with `Ctrl+Shift+R`. Check the Actions tab for a green check.

**Build failed (red X in Actions).** Open the run and read the `python build.py` step. Usually a broken line in a post's top section, like a missing `---`.

**Pages CMS shows "No configuration".** `.pages.yml` is missing or was uploaded without its leading dot.

**Nothing runs after uploading `.github`.** The browser dropped the leading dot. Create `.github/workflows/deploy.yml` with **Add file > Create new file** and paste the contents.

**Pages CMS disappears someday.** The site keeps working. Edit the files on GitHub instead, or try another Git-based editor like Decap CMS.

---

## 10. Open items

- Add a LinkedIn link and email in Site settings, if wanted.
- Add a photo on the About page, if wanted.
- Put the domain renewal date on the calendar.
- Back up the repo to the NAS now and then (Code > Download ZIP).
